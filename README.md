# AI Career Guidance Application

An AI-powered career development platform that helps students and job seekers build professional resumes, analyze ATS compatibility, identify skill gaps, explore job opportunities, and receive personalized career guidance.

Built using Python, Streamlit, and Google Gemini AI, the application provides intelligent resume analysis, AI-powered recommendations, resume generation, job search, certificate verification, and career analytics — all through a user-friendly interface.

## Key Features

- AI-Powered Resume Analysis
- ATS Score Evaluation
- Intelligent Resume Builder
- Personalized Career Recommendations
- Job Search and Career Resources
- Skill Gap Analysis
- Certificate Verification
- Interactive Dashboard and Analytics
- User Feedback and Profile Management

## Technology Stack

- **Programming Language:** Python
- **Frontend:** Streamlit
- **AI Integration:** Google Gemini AI
- **Data Processing:** Pandas, NumPy
- **Machine Learning:** Scikit-learn
- **Natural Language Processing:** NLP
- **Database:** SQLite and PostgreSQL (Supabase)
- **Data Visualization:** Plotly

## Streamlit Deployment

The login and signup functionality requires a hosted PostgreSQL database. Streamlit Cloud does not provide a local PostgreSQL server. Therefore, a managed PostgreSQL database such as Supabase is required for deployment.

### 1. Supabase Database Setup

1. Create a project in [Supabase](https://supabase.com/).
2. Open your Supabase project dashboard.
3. Navigate to **Connect**.
4. Select the **Session Pooler** connection method.
5. Copy the database connection details.
6. Keep the following information available:
   - Host
   - Port
   - Database name
   - Username
   - Password

**Note:** Use the Session Pooler connection details when configuring the Streamlit deployment.

### 2. Configure Streamlit Secrets

1. Open your application in [Streamlit Community Cloud](https://share.streamlit.io/).
2. Navigate to your application settings.
3. Open **Settings → Secrets**.
4. Add the following configuration:

```toml
DATABASE_URL = "postgresql://POOLER_USERNAME:ENCODED_PASSWORD@POOLER_HOST:5432/postgres?sslmode=require"
```

Replace the placeholders with your actual Supabase Session Pooler credentials.

**Important:**
- Use the exact hostname and username provided by Supabase.
- URL-encode special characters in the password when using `DATABASE_URL`.
- Keep database credentials inside Streamlit Secrets.
- Never commit actual database credentials to your GitHub repository.
- Do not share database passwords publicly.

### 3. Database Connection Configuration

The application should read the database connection string from Streamlit Secrets using:

```python
import streamlit as st
import psycopg2

DATABASE_URL = st.secrets["DATABASE_URL"]

connection = psycopg2.connect(
    DATABASE_URL,
    connect_timeout=10
)
```

The database connection should be initialized and managed by the application's database module.

### 4. Database Initialization

The authentication tables are created automatically when the login or signup page loads, provided that the database connection and initialization code execute successfully.

Ensure that:

- The Supabase PostgreSQL database is accessible.
- The application reads the correct `DATABASE_URL`.
- The required PostgreSQL driver is installed.
- Database initialization is completed before authentication operations.

### 5. Deployment Verification

After configuring the database secrets:

1. Save the Streamlit Secrets configuration.
2. Restart or reboot the Streamlit application.
3. Open the deployed application.
4. Verify the database connection.
5. Test the login and signup functionality.

If the database connection fails, check the Streamlit application runtime logs and verify the Supabase connection details.

## Environment Variables and Secrets

The application may require additional API keys and configuration values depending on the enabled features.

Store all sensitive configuration values in Streamlit Secrets rather than hardcoding them in the source code.

Examples include:

- PostgreSQL database connection string
- Google Gemini API key
- Other external service API keys, if applicable

Never upload passwords, API keys, or private credentials to public repositories.

## Installation and Local Development

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd YOUR_PROJECT_DIRECTORY
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment:

**Windows:**
```bash
venv\Scripts\activate
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
streamlit run app.py
```

Replace `app.py` with the actual Streamlit entry-point filename if it differs.

## Project Overview

The AI Career Guidance Application aims to simplify career development by combining artificial intelligence, resume intelligence, skill analysis, and career resources in one platform.

It helps users understand their professional strengths, improve their resumes, identify missing skills, and make informed career decisions through AI-powered recommendations.

---

**Developed by:** Vignesh Babu Guthi
