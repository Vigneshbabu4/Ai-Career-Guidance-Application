import streamlit as st
from utils.auth import (
    login_user, register_user, init_auth_tables,
    get_user_resumes, get_user_job_history, save_user_resume,
    save_job_history, delete_user_resume
)
from streamlit_lottie import st_lottie
import requests


def load_lottie_url(url: str):
    """Load Lottie animation from URL"""
    try:
        r = requests.get(url)
        if r.status_code != 200:
            return None
        return r.json()
    except:
        return None


def init_auth_state():
    """Initialize authentication-related session state variables"""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'user' not in st.session_state:
        st.session_state.user = None
    if 'auth_page' not in st.session_state:
        st.session_state.auth_page = 'login'
    if 'show_auth' not in st.session_state:
        st.session_state.show_auth = True


def _ensure_auth_tables():
    try:
        init_auth_tables()
    except RuntimeError as e:
        st.error(str(e))
        st.stop()


def render_login_page():
    """Render the login page"""
    _ensure_auth_tables()
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("""
            <div style="text-align: center; margin-bottom: 2rem;">
                <h1 style="color: #4CAF50; font-size: 2.5rem;">Welcome Back</h1>
                <p style="color: #666; font-size: 1.1rem;">Sign in to access your resumes and job history</p>
            </div>
        """, unsafe_allow_html=True)
        
        # Load login animation
        lottie_login = load_lottie_url("https://assets5.lottiefiles.com/packages/lf20_xyadoh9h.json")
        if lottie_login:
            st_lottie(lottie_login, height=200, key="login_animation")
        
        with st.form("login_form", clear_on_submit=True):
            email = st.text_input("📧 Email", placeholder="Enter your email", key="login_email")
            password = st.text_input("🔒 Password", type="password", placeholder="Enter your password", key="login_password")
            
            col_btn1, col_btn2 = st.columns(2)
            
            with col_btn1:
                submit = st.form_submit_button("Sign In", use_container_width=True, type="primary")
            
            with col_btn2:
                signup_btn = st.form_submit_button("Create Account", use_container_width=True)
                if signup_btn:
                    st.session_state.auth_page = 'signup'
                    st.rerun()
            
            if submit:
                if not email or not password:
                    st.error("Please fill in all fields")
                else:
                    with st.spinner("Signing in..."):
                        result = login_user(email, password)
                        
                        if result['success']:
                            st.session_state.authenticated = True
                            st.session_state.user = result['user']
                            st.session_state.show_auth = False
                            st.success("Login successful! Redirecting...")
                            st.rerun()
                        else:
                            st.error(result['message'])
        
        # Switch to signup link
        st.markdown("""
            <div style="text-align: center; margin-top: 1rem;">
                <p>Don't have an account? 
                <span style="color: #4CAF50; cursor: pointer;" onclick="window.location.reload()">
                    Sign up here
                </span></p>
            </div>
        """, unsafe_allow_html=True)
        
        if st.button("Don't have an account? Sign Up", use_container_width=True, type="secondary"):
            st.session_state.auth_page = 'signup'
            st.rerun()


def render_signup_page():
    """Render the signup page"""
    _ensure_auth_tables()
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("""
            <div style="text-align: center; margin-bottom: 2rem;">
                <h1 style="color: #4CAF50; font-size: 2.5rem;">Create Account</h1>
                <p style="color: #666; font-size: 1.1rem;">Join AI Smart Career Guidance and manage your career</p>
            </div>
        """, unsafe_allow_html=True)
        
        # Load signup animation
        lottie_signup = load_lottie_url("https://assets5.lottiefiles.com/packages/lf20_xyadoh9h.json")
        if lottie_signup:
            st_lottie(lottie_signup, height=200, key="signup_animation")
        
        with st.form("signup_form", clear_on_submit=True):
            full_name = st.text_input("👤 Full Name", placeholder="Enter your full name", key="signup_name")
            email = st.text_input("📧 Email", placeholder="Enter your email", key="signup_email")
            password = st.text_input("🔒 Password", type="password", placeholder="Create a password (min 6 characters)", key="signup_password")
            confirm_password = st.text_input("🔒 Confirm Password", type="password", placeholder="Confirm your password", key="signup_confirm")
            
            col_btn1, col_btn2 = st.columns(2)
            
            with col_btn1:
                submit = st.form_submit_button("Create Account", use_container_width=True, type="primary")
            
            with col_btn2:
                login_btn = st.form_submit_button("Back to Login", use_container_width=True)
                if login_btn:
                    st.session_state.auth_page = 'login'
                    st.rerun()
            
            if submit:
                if not full_name or not email or not password or not confirm_password:
                    st.error("Please fill in all fields")
                elif password != confirm_password:
                    st.error("Passwords do not match")
                elif len(password) < 6:
                    st.error("Password must be at least 6 characters long")
                else:
                    with st.spinner("Creating your account..."):
                        result = register_user(email, password, full_name)
                        
                        if result['success']:
                            st.session_state.authenticated = True
                            st.session_state.user = result['user']
                            st.session_state.show_auth = False
                            st.success("Account created successfully! Welcome!")
                            st.rerun()
                        else:
                            st.error(result['message'])
        
        # Back to login
        if st.button("Already have an account? Sign In", use_container_width=True, type="secondary"):
            st.session_state.auth_page = 'login'
            st.rerun()


def render_auth_page():
    """Main entry point for authentication pages"""
    init_auth_state()
    
    if st.session_state.auth_page == 'login':
        render_login_page()
    else:
        render_signup_page()


def render_user_sidebar():
    """Render user info in sidebar when authenticated"""
    if st.session_state.get('authenticated') and st.session_state.get('user'):
        user = st.session_state.user
        
        st.markdown("""
            <div style="
                background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
                border-radius: 10px;
                padding: 1rem;
                margin-bottom: 1rem;
                color: white;
            ">
                <h4 style="margin: 0; color: white;">👤 {}</h4>
                <p style="margin: 0; font-size: 0.8rem; opacity: 0.8;">{}</p>
            </div>
        """.format(user.get('full_name', 'User'), user.get('email', '')), unsafe_allow_html=True)
        
        if st.button("🚪 Logout", use_container_width=True, type="secondary"):
            # Clear authentication state
            st.session_state.authenticated = False
            st.session_state.user = None
            st.session_state.show_auth = True
            st.session_state.auth_page = 'login'
            st.rerun()
        
        st.markdown("---")


def require_auth():
    """Check if user is authenticated, if not show auth page"""
    init_auth_state()
    
    if not st.session_state.get('authenticated', False):
        render_auth_page()
        return False
    return True


def get_current_user_id():
    """Get the current authenticated user's ID"""
    if st.session_state.get('authenticated') and st.session_state.get('user'):
        return st.session_state.user.get('id')
    return None


def get_current_user():
    """Get the current authenticated user's data"""
    if st.session_state.get('authenticated'):
        return st.session_state.get('user')
    return None


def render_user_profile():
    """Render user profile page with their data"""
    if not require_auth():
        return
    
    user = get_current_user()
    user_id = get_current_user_id()
    
    st.markdown("""
        <div style="text-align: center; margin-bottom: 2rem;">
            <h1 style="color: #4CAF50;">My Profile</h1>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("""
            <div style="
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                border-radius: 15px;
                padding: 2rem;
                text-align: center;
                color: white;
            ">
                <div style="
                    width: 100px;
                    height: 100px;
                    background: white;
                    border-radius: 50%;
                    margin: 0 auto 1rem auto;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-size: 3rem;
                ">👤</div>
                <h3 style="color: white; margin: 0;">{}</h3>
                <p style="opacity: 0.9; margin: 0.5rem 0;">{}</p>
                <p style="opacity: 0.7; font-size: 0.8rem; margin: 0;">
                    Member since: {}
                </p>
            </div>
        """.format(
            user.get('full_name', 'User'),
            user.get('email', ''),
            user.get('created_at', 'N/A')[:10] if user.get('created_at') else 'N/A'
        ), unsafe_allow_html=True)
    
    with col2:
        # Tabs for different sections
        tab1, tab2, tab3 = st.tabs(["📄 My Resumes", "💼 Job History", "📊 Activity"])
        
        with tab1:
            resumes = get_user_resumes(user_id)
            
            if resumes:
                st.write(f"You have {len(resumes)} saved resume(s)")
                
                for resume in resumes:
                    with st.container():
                        col_resume1, col_resume2, col_resume3 = st.columns([3, 1, 1])
                        
                        with col_resume1:
                            st.write(f"**{resume.get('resume_name', 'Untitled Resume')}**")
                            st.caption(f"Created: {resume.get('created_at', 'N/A')[:10]}")
                        
                        with col_resume2:
                            if resume.get('ats_score'):
                                st.metric("ATS Score", f"{resume['ats_score']:.0f}%")
                        
                        with col_resume3:
                            if st.button("🗑️", key=f"delete_resume_{resume['id']}"):
                                result = delete_user_resume(user_id, resume['id'])
                                if result['success']:
                                    st.success("Deleted!")
                                    st.rerun()
                                else:
                                    st.error(result['message'])
                        
                        st.markdown("---")
            else:
                st.info("You haven't saved any resumes yet. Go to Resume Builder to create one!")
        
        with tab2:
            jobs = get_user_job_history(user_id)
            
            if jobs:
                st.write(f"You have {len(jobs)} job record(s)")
                
                for job in jobs:
                    with st.container():
                        st.write(f"**{job.get('job_title', 'Unknown Position')}** at {job.get('company', 'Unknown Company')}")
                        st.caption(f"📍 {job.get('location', 'N/A')} | 📅 {job.get('start_date', 'N/A')} to {job.get('end_date', 'Present') if job.get('is_current') else job.get('end_date', 'N/A')}")
                        
                        if job.get('description'):
                            st.write(job['description'][:200] + "..." if len(job['description']) > 200 else job['description'])
                        
                        st.markdown("---")
            else:
                st.info("No job history added yet. Your job applications will appear here.")
        
        with tab3:
            st.write("### Recent Activity")
            st.info("Activity tracking coming soon!")


def logout_user():
    """Logout the current user"""
    st.session_state.authenticated = False
    st.session_state.user = None
    st.session_state.show_auth = True
    st.session_state.auth_page = 'login'
