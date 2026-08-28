import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-fallback-key-CHANGE-IN-PROD')
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'jwt-fallback-key-CHANGE-IN-PROD')

    # Supabase / PostgreSQL connection
    database_url = os.environ.get('DATABASE_URL', '').strip()
    if not database_url or 'YOUR-PROJECT-REF' in database_url or 'YOUR-PASSWORD' in database_url:
        database_url = 'sqlite:///app.db'
    SQLALCHEMY_DATABASE_URI = database_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # --- Phase 1.5: Session Hardening ---
    # Prevents JavaScript from reading the session cookie (XSS protection)
    SESSION_COOKIE_HTTPONLY = True
    # 'Lax' prevents CSRF in most cases without breaking normal navigation
    SESSION_COOKIE_SAMESITE = 'Lax'
    # Set True in production (requires HTTPS). False here for local dev.
    SESSION_COOKIE_SECURE = os.environ.get('FLASK_ENV') == 'production'
    # Sessions expire after 8 hours of inactivity
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)
    # Make all sessions permanent (respects PERMANENT_SESSION_LIFETIME)
    SESSION_PERMANENT = True

