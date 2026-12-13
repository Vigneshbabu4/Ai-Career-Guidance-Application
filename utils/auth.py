import psycopg2
from psycopg2.extras import RealDictCursor
import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError
import hashlib
import os
from datetime import datetime
from typing import Optional, Dict, Any, List

def _get_setting(name: str) -> Optional[str]:
    """Read a database setting from the environment or Streamlit secrets."""
    if name in os.environ:
        return os.environ[name]

    try:
        return st.secrets.get(name)
    except StreamlitSecretNotFoundError:
        return None


def get_postgres_connection():
    """Create and return a PostgreSQL database connection"""
    database_url = _get_setting('DATABASE_URL')

    if database_url:
        try:
            return psycopg2.connect(
                database_url,
                connect_timeout=10,
                sslmode="require",
            )
        except psycopg2.Error as e:
            raise RuntimeError(
                "Could not connect to the configured PostgreSQL database. "
                "Check the DATABASE_URL secret and ensure the database is reachable."
            ) from e

    try:
        postgres_secrets = st.secrets.get("connections", {}).get("postgresql", {})
    except StreamlitSecretNotFoundError:
        postgres_secrets = {}

    if postgres_secrets:
        if postgres_secrets.get("dialect", "postgresql") != "postgresql":
            raise RuntimeError("The configured database connection must use PostgreSQL.")
        config = {
            'host': postgres_secrets.get('host'),
            'database': postgres_secrets.get('database'),
            'user': postgres_secrets.get('username'),
            'password': postgres_secrets.get('password'),
            'port': postgres_secrets.get('port') or '5432',
            'sslmode': postgres_secrets.get('sslmode') or 'require',
        }
    else:
        config = {
            'host': _get_setting('DB_HOST'),
            'database': _get_setting('DB_NAME'),
            'user': _get_setting('DB_USER'),
            'password': _get_setting('DB_PASSWORD'),
            'port': _get_setting('DB_PORT') or '5432',
        }

    missing_settings = [
        name for name, value in config.items()
        if name not in ('port', 'sslmode') and not value
    ]
    if missing_settings:
        raise RuntimeError(
            "PostgreSQL is not configured. Add a hosted database connection "
            "as DATABASE_URL or [connections.postgresql] in Streamlit secrets, "
            "or set DB_HOST, DB_NAME, DB_USER, and DB_PASSWORD. See the "
            "deployment section in README.md."
        )

    try:
        return psycopg2.connect(**config)
    except psycopg2.Error as e:
        raise RuntimeError(
            "Could not connect to the configured PostgreSQL database. "
            "Check the database settings and ensure the database is reachable."
        ) from e


def init_auth_tables():
    """Initialize PostgreSQL tables for authentication and user data"""
    conn = get_postgres_connection()
    cursor = conn.cursor()
    
    try:
        # Create users table for authentication
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                email VARCHAR(255) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                full_name VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP
            )
        ''')
        
        # Create user_resumes table to store user's resume history
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_resumes (
                id SERIAL PRIMARY KEY,
                user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                resume_name VARCHAR(255),
                resume_data JSONB,
                ats_score FLOAT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create user_job_history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_job_history (
                id SERIAL PRIMARY KEY,
                user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                job_title VARCHAR(255),
                company VARCHAR(255),
                location VARCHAR(255),
                description TEXT,
                start_date DATE,
                end_date DATE,
                is_current BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create user_sessions table for session management
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_sessions (
                id SERIAL PRIMARY KEY,
                user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                session_token VARCHAR(255) UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP NOT NULL
            )
        ''')
        
        # Create user_analysis_history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_analysis_history (
                id SERIAL PRIMARY KEY,
                user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                resume_id INTEGER REFERENCES user_resumes(id) ON DELETE CASCADE,
                analysis_data JSONB,
                job_role VARCHAR(255),
                score INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        print("PostgreSQL authentication tables initialized successfully")
    except Exception as e:
        print(f"Error initializing auth tables: {e}")
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def hash_password(password: str) -> str:
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()


def register_user(email: str, password: str, full_name: str) -> Dict[str, Any]:
    """Register a new user"""
    conn = get_postgres_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        # Check if user already exists
        cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
        if cursor.fetchone():
            return {"success": False, "message": "User with this email already exists"}
        
        # Hash password and insert user
        password_hash = hash_password(password)
        cursor.execute('''
            INSERT INTO users (email, password_hash, full_name)
            VALUES (%s, %s, %s)
            RETURNING id, email, full_name, created_at
        ''', (email, password_hash, full_name))
        
        user = cursor.fetchone()
        conn.commit()
        
        return {
            "success": True,
            "message": "User registered successfully",
            "user": dict(user)
        }
    except Exception as e:
        conn.rollback()
        return {"success": False, "message": f"Registration failed: {str(e)}"}
    finally:
        cursor.close()
        conn.close()


def login_user(email: str, password: str) -> Dict[str, Any]:
    """Authenticate user and return user data"""
    conn = get_postgres_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        password_hash = hash_password(password)
        
        cursor.execute('''
            SELECT id, email, full_name, created_at
            FROM users
            WHERE email = %s AND password_hash = %s
        ''', (email, password_hash))
        
        user = cursor.fetchone()
        
        if user:
            # Update last login
            cursor.execute('''
                UPDATE users
                SET last_login = CURRENT_TIMESTAMP
                WHERE id = %s
            ''', (user['id'],))
            conn.commit()
            
            return {
                "success": True,
                "message": "Login successful",
                "user": dict(user)
            }
        else:
            return {
                "success": False,
                "message": "Invalid email or password"
            }
    except Exception as e:
        return {"success": False, "message": f"Login failed: {str(e)}"}
    finally:
        cursor.close()
        conn.close()


def get_user_by_id(user_id: int) -> Optional[Dict[str, Any]]:
    """Get user by ID"""
    conn = get_postgres_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        cursor.execute('''
            SELECT id, email, full_name, created_at, last_login
            FROM users
            WHERE id = %s
        ''', (user_id,))
        
        user = cursor.fetchone()
        return dict(user) if user else None
    except Exception as e:
        print(f"Error getting user: {e}")
        return None
    finally:
        cursor.close()
        conn.close()


def save_user_resume(user_id: int, resume_name: str, resume_data: Dict, ats_score: float = None) -> Dict[str, Any]:
    """Save user's resume to PostgreSQL"""
    conn = get_postgres_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        import json
        cursor.execute('''
            INSERT INTO user_resumes (user_id, resume_name, resume_data, ats_score)
            VALUES (%s, %s, %s, %s)
            RETURNING id, created_at
        ''', (user_id, resume_name, json.dumps(resume_data), ats_score))
        
        result = cursor.fetchone()
        conn.commit()
        
        return {
            "success": True,
            "resume_id": result['id'],
            "created_at": result['created_at']
        }
    except Exception as e:
        conn.rollback()
        return {"success": False, "message": f"Failed to save resume: {str(e)}"}
    finally:
        cursor.close()
        conn.close()


def get_user_resumes(user_id: int) -> List[Dict[str, Any]]:
    """Get all resumes for a user"""
    conn = get_postgres_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        cursor.execute('''
            SELECT id, resume_name, resume_data, ats_score, created_at, updated_at
            FROM user_resumes
            WHERE user_id = %s
            ORDER BY created_at DESC
        ''', (user_id,))
        
        resumes = cursor.fetchall()
        return [dict(resume) for resume in resumes]
    except Exception as e:
        print(f"Error getting user resumes: {e}")
        return []
    finally:
        cursor.close()
        conn.close()


def save_job_history(user_id: int, job_data: Dict[str, Any]) -> Dict[str, Any]:
    """Save user's job history"""
    conn = get_postgres_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        cursor.execute('''
            INSERT INTO user_job_history 
            (user_id, job_title, company, location, description, start_date, end_date, is_current)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id, created_at
        ''', (
            user_id,
            job_data.get('job_title'),
            job_data.get('company'),
            job_data.get('location'),
            job_data.get('description'),
            job_data.get('start_date'),
            job_data.get('end_date'),
            job_data.get('is_current', False)
        ))
        
        result = cursor.fetchone()
        conn.commit()
        
        return {
            "success": True,
            "job_id": result['id'],
            "created_at": result['created_at']
        }
    except Exception as e:
        conn.rollback()
        return {"success": False, "message": f"Failed to save job history: {str(e)}"}
    finally:
        cursor.close()
        conn.close()


def get_user_job_history(user_id: int) -> List[Dict[str, Any]]:
    """Get job history for a user"""
    conn = get_postgres_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        cursor.execute('''
            SELECT id, job_title, company, location, description, start_date, end_date, is_current, created_at
            FROM user_job_history
            WHERE user_id = %s
            ORDER BY start_date DESC
        ''', (user_id,))
        
        jobs = cursor.fetchall()
        return [dict(job) for job in jobs]
    except Exception as e:
        print(f"Error getting job history: {e}")
        return []
    finally:
        cursor.close()
        conn.close()


def save_analysis_history(user_id: int, resume_id: int, analysis_data: Dict, job_role: str, score: int) -> Dict[str, Any]:
    """Save analysis history for a user"""
    conn = get_postgres_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        import json
        cursor.execute('''
            INSERT INTO user_analysis_history (user_id, resume_id, analysis_data, job_role, score)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id, created_at
        ''', (user_id, resume_id, json.dumps(analysis_data), job_role, score))
        
        result = cursor.fetchone()
        conn.commit()
        
        return {
            "success": True,
            "analysis_id": result['id'],
            "created_at": result['created_at']
        }
    except Exception as e:
        conn.rollback()
        return {"success": False, "message": f"Failed to save analysis: {str(e)}"}
    finally:
        cursor.close()
        conn.close()


def get_user_analysis_history(user_id: int) -> List[Dict[str, Any]]:
    """Get analysis history for a user"""
    conn = get_postgres_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        cursor.execute('''
            SELECT h.id, h.resume_id, h.analysis_data, h.job_role, h.score, h.created_at, r.resume_name
            FROM user_analysis_history h
            LEFT JOIN user_resumes r ON h.resume_id = r.id
            WHERE h.user_id = %s
            ORDER BY h.created_at DESC
        ''', (user_id,))
        
        analyses = cursor.fetchall()
        return [dict(analysis) for analysis in analyses]
    except Exception as e:
        print(f"Error getting analysis history: {e}")
        return []
    finally:
        cursor.close()
        conn.close()


def delete_user_resume(user_id: int, resume_id: int) -> Dict[str, Any]:
    """Delete a user's resume"""
    conn = get_postgres_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            DELETE FROM user_resumes
            WHERE id = %s AND user_id = %s
        ''', (resume_id, user_id))
        
        conn.commit()
        
        if cursor.rowcount > 0:
            return {"success": True, "message": "Resume deleted successfully"}
        else:
            return {"success": False, "message": "Resume not found"}
    except Exception as e:
        conn.rollback()
        return {"success": False, "message": f"Failed to delete resume: {str(e)}"}
    finally:
        cursor.close()
        conn.close()
