AI Career Guidance Application

An AI-powered career development platform that helps students and job seekers build professional resumes, analyze ATS compatibility, identify skill gaps, explore job opportunities, and receive personalized career guidance.

Built using Python, Streamlit, and Google Gemini AI, the application provides intelligent resume analysis, AI-powered recommendations, resume generation, job search, certificate verification, and career analytics — all through a user-friendly interface.

Key Features:

- AI-Powered Resume Analysis
- ATS Score Evaluation
- Intelligent Resume Builder
- Personalized Career Recommendations
- Job Search and Career Resources
- Skill Gap Analysis
- Certificate Verification
- Interactive Dashboard and Analytics
- User Feedback and Profile Management

Technology Stack: Python | Streamlit | Google Gemini AI | Pandas | NumPy | Scikit-learn | NLP | SQLite | Plotly

## Streamlit deployment

The login and signup pages require a hosted PostgreSQL database. Streamlit
Cloud does not provide a PostgreSQL server on `localhost`, so provision a
managed PostgreSQL database and add its connection details in the app's
**Settings → Secrets**. The app accepts either a connection URL:

```toml
[connections.postgresql]
dialect = "postgresql"
host = "aws-1-ap-northeast-1.pooler.supabase.com"
port = 5432
database = "postgres"
username = "postgres.gzuwfbdwpitgezaimxtg"
password = ":VIgneshbabu%40123@"
```

or separate settings:

```toml
DB_HOST = "aws-1-ap-northeast-1.pooler.supabase.com"
DB_NAME = "postgres"
DB_USER = "postgres.gzuwfbdwpitgezaimxtg"
DB_PASSWORD = "vigneshbabu%4046"
DB_PORT = "5432"
```

For Streamlit's connection-section format, use:

```toml
[connections.postgresql]
dialect = "postgresql"
host = "aws-1-ap-northeast-1.pooler.supabase.com"
port = 5432
database = "postgres"
username = "postgres.gzuwfbdwpitgezaimxtg"
password = ":vigneshbabu%4046"
```

For this section, enter the database password as-is (not URL-encoded). URL
encoding applies only when the password is embedded in `DATABASE_URL`.

Keep actual credentials in Streamlit secrets, not in this repository. The
authentication tables are created automatically when the login or signup page
loads.

Developed by: Vignesh Babu Guthi
