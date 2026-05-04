"""Helper functions to save user activity"""
import streamlit as st
from utils.auth_ui import get_current_user_id
from utils.auth import save_analysis_history, save_user_resume

def save_resume_analysis(resume_score, ats_score, model_used, full_response, 
                        analysis_result, selected_role, custom_job_description=""):
    """Save resume analysis to user history"""
    try:
        user_id = get_current_user_id()
        if not user_id:
            return False
            
        # Prepare resume data
        resume_name = f"{st.session_state.get('candidate_name', 'Candidate')}_Resume"
        resume_data = {
            'candidate_name': st.session_state.get('candidate_name', 'Candidate'),
            'email': st.session_state.get('candidate_email', ''),
            'phone': st.session_state.get('candidate_phone', ''),
            'experience': st.session_state.get('experience_years', 0),
            'skills': st.session_state.get('skills', []),
            'education': st.session_state.get('education', []),
            'job_role': selected_role
        }
        
        # Save or get resume
        resume_result = save_user_resume(user_id, resume_name, resume_data, ats_score)
        resume_id = resume_result.get('resume_id')
        
        # Save analysis history
        if resume_id and resume_result.get('success'):
            analysis_data = {
                'score': resume_score,
                'ats_score': ats_score,
                'model_used': model_used,
                'full_response': full_response,
                'strengths': analysis_result.get("strengths", []),
                'weaknesses': analysis_result.get("weaknesses", []),
                'used_custom_job_desc': st.session_state.get('used_custom_job_desc', False),
                'custom_job_description': custom_job_description if st.session_state.get('used_custom_job_desc', False) else ""
            }
            result = save_analysis_history(user_id, resume_id, analysis_data, selected_role, resume_score)
            return result.get('success', False)
        
        return False
    except Exception as e:
        print(f"Could not save analysis history: {e}")
        return False
