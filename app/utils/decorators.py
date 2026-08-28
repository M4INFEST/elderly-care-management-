"""
Phase 1.1 — RBAC Decorators
Provides @login_required and @role_required(*roles) for all blueprints.
These enforce authentication and authorization at the route level.
Integration: imported directly in patient.py, caregiver.py, doctor.py, and all api_*.py blueprints.
"""
from functools import wraps
from flask import session, redirect, url_for, abort, request, g
from datetime import datetime


# Maps a role to its dedicated login portal URL
_ROLE_LOGIN_MAP = {
    'patient':   'auth.login_patient',
    'caregiver': 'auth.login_caregiver',
    'doctor':    'auth.login_doctor',
    'clinician': 'auth.login_doctor',   # clinicians share the doctor portal
}


def login_required(f):
    """
    Ensures the user is authenticated. If not, redirects them to the
    appropriate role-based login page (if role is known from the URL)
    or to the landing page as a fallback.
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            # Try to detect which portal from the request URL prefix
            path = request.path
            if path.startswith('/patient'):
                return redirect(url_for('auth.login_patient'))
            elif path.startswith('/caregiver'):
                return redirect(url_for('auth.login_caregiver'))
            elif path.startswith('/doctor') or path.startswith('/clinician'):
                return redirect(url_for('auth.login_doctor'))
            return redirect(url_for('auth.login_caregiver'))
        return f(*args, **kwargs)
    return decorated


def role_required(*allowed_roles):
    """
    Ensures the authenticated user's role is in allowed_roles.
    Returns HTTP 403 Forbidden if not — prevents URL-guessing attacks.

    Usage:
        @role_required('caregiver')
        @role_required('doctor', 'clinician')
    """
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            user_role = session.get('user_role')
            if user_role not in allowed_roles:
                abort(403)
            return f(*args, **kwargs)
        return decorated
    return decorator


def api_login_required(f):
    """
    For JSON API endpoints: returns 401 JSON instead of redirecting.
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            from flask import jsonify
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated


def api_role_required(*allowed_roles):
    """
    For JSON API endpoints: returns 403 JSON instead of aborting with HTML.
    """
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            user_role = session.get('user_role')
            if user_role not in allowed_roles:
                from flask import jsonify
                return jsonify({'error': 'Access denied: insufficient role'}), 403
            return f(*args, **kwargs)
        return decorated
    return decorator
