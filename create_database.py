import psycopg2
from psycopg2 import OperationalError

def create_database():
    """Create the AIhire database if it doesn't exist"""
    
    # Connect to PostgreSQL default database (postgres)
    try:
        # First connect to the default 'postgres' database
        conn = psycopg2.connect(
            host='localhost',
            database='postgres',  # Connect to default database first
            user='postgres',
            password='123456789',
            port='5432'
        )
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Create the AIhire database
        cursor.execute('CREATE DATABASE "AIhire";')
        print("Database 'AIhire' created successfully!")
        
        cursor.close()
        conn.close()
        
    except OperationalError as e:
        if "already exists" in str(e):
            print("Database 'AIhire' already exists!")
        else:
            print(f"Error creating database: {e}")
            print("Please ensure PostgreSQL is running and accessible with the provided credentials.")
    except Exception as e:
        print(f"Unexpected error: {e}")

if __name__ == "__main__":
    create_database()
