"""
Phase 1.3 — Isolated Login Portals
Three separate login portals: patient, caregiver, doctor.
Each POST handler validates that the submitted account's role matches the portal.
A doctor account is REJECTED at the patient portal — enforced server-side, not just UI.
"""
from flask import Blueprint, request, jsonify, render_template, redirect, url_for, session, flash
from flask_bcrypt import check_password_hash
from flask_jwt_extended import create_access_token
from app.extensions import db, limiter
from app.models.user import User

auth_bp = Blueprint('auth', __name__, template_folder='../templates/auth')


# ─────────────────────────────────────────────
# Shared helpers
# ─────────────────────────────────────────────

def _establish_session(user: User):
    """Write the authenticated user into the Flask session."""
    session.permanent = True
    session['user_id'] = user.id
    session['user_role'] = user.role
    session['user_name'] = user.name
    session['user_email'] = user.email


def _redirect_by_role(role: str):
    """After login, send the user to their own dashboard."""
    if role == 'patient':
        return redirect(url_for('patient.home'))
    if role == 'caregiver':
        return redirect(url_for('caregiver.dashboard'))
    if role in ('doctor', 'clinician'):
        return redirect(url_for('doctor.dashboard'))
    return redirect(url_for('landing'))


def _portal_login(expected_role: str, portal_get_endpoint: str, flash_redirect: str):
    """
    Generic login handler used by all three portal POST routes.
    Validates credentials AND verifies the account role matches the portal.
    """
    data = request.form
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    user = User.query.filter_by(email=email).first()

    # Credential check
    if not user or not check_password_hash(user.password_hash, password):
        flash('Invalid email or password.', 'error')
        return redirect(url_for(flash_redirect))

    # Role isolation check — this is the key security gate
    allowed = [expected_role]
    if expected_role == 'doctor':
        allowed = ['doctor', 'clinician']

    if user.role not in allowed:
        flash(
            f'This account is registered as a {user.role.title()}. '
            f'Please use the {user.role.title()} Portal to sign in.',
            'error'
        )
        return redirect(url_for(flash_redirect))

    _establish_session(user)
    return _redirect_by_role(user.role)


# ─────────────────────────────────────────────
# Patient Portal
# ─────────────────────────────────────────────

@auth_bp.route('/login/patient', methods=['GET'])
def login_patient():
    if 'user_id' in session and session.get('user_role') == 'patient':
        return redirect(url_for('patient.home'))
    return render_template('auth/login_patient.html')


@auth_bp.route('/login/patient', methods=['POST'])
@limiter.limit('5 per minute')
def login_patient_post():
    return _portal_login('patient', 'auth.login_patient', 'auth.login_patient')


# ─────────────────────────────────────────────
# Caregiver Portal
# ─────────────────────────────────────────────

@auth_bp.route('/login/caregiver', methods=['GET'])
def login_caregiver():
    if 'user_id' in session and session.get('user_role') == 'caregiver':
        return redirect(url_for('caregiver.dashboard'))
    return render_template('auth/login_caregiver.html')


@auth_bp.route('/login/caregiver', methods=['POST'])
@limiter.limit('5 per minute')
def login_caregiver_post():
    return _portal_login('caregiver', 'auth.login_caregiver', 'auth.login_caregiver')


# ─────────────────────────────────────────────
# Doctor Portal
# ─────────────────────────────────────────────

@auth_bp.route('/login/doctor', methods=['GET'])
def login_doctor():
    if 'user_id' in session and session.get('user_role') in ('doctor', 'clinician'):
        return redirect(url_for('doctor.dashboard'))
    return render_template('auth/login_doctor.html')


@auth_bp.route('/login/doctor', methods=['POST'])
@limiter.limit('5 per minute')
def login_doctor_post():
    return _portal_login('doctor', 'auth.login_doctor', 'auth.login_doctor')


# ─────────────────────────────────────────────
# Legacy /login redirect (handles old links)
# ─────────────────────────────────────────────

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Backward-compatibility redirect to caregiver portal (most common user)."""
    return redirect(url_for('auth.login_caregiver'))


# ─────────────────────────────────────────────
# Register
# ─────────────────────────────────────────────

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    from flask_bcrypt import generate_password_hash
    preselected_role = request.args.get('role', 'patient').lower()

    if request.method == 'GET':
        return render_template('auth/register.html', preselected_role=preselected_role)

    data = request.form if not request.is_json else request.get_json()
    role = data.get('role', preselected_role)

    if User.query.filter_by(email=data['email'].strip().lower()).first():
        if not request.is_json:
            flash('Email address is already registered. Please sign in.', 'error')
            return redirect(url_for('auth.register', role=role))
        return jsonify({'msg': 'Email already exists'}), 400

    hashed = generate_password_hash(data['password']).decode('utf-8')
    user = User(
        email=data['email'].strip().lower(),
        password_hash=hashed,
        role=role,
        name=data['name'].strip()
    )
    db.session.add(user)
    db.session.commit()

    if request.is_json:
        return jsonify({'msg': 'User created'}), 201

    _establish_session(user)
    return _redirect_by_role(user.role)


# ─────────────────────────────────────────────
# Logout
# ─────────────────────────────────────────────

@auth_bp.route('/logout')
def logout():
    role = session.get('user_role', '')
    session.clear()
    # Redirect to appropriate login portal after logout
    if role == 'patient':
        return redirect(url_for('auth.login_patient'))
    if role == 'caregiver':
        return redirect(url_for('auth.login_caregiver'))
    if role in ('doctor', 'clinician'):
        return redirect(url_for('auth.login_doctor'))
    return redirect(url_for('auth.login_caregiver'))


# ─────────────────────────────────────────────
# JWT API login (for programmatic access)
# ─────────────────────────────────────────────

@auth_bp.route('/api/token', methods=['POST'])
@limiter.limit('10 per minute')
def api_token():
    """Returns a JWT access token for API clients (IoT devices, mobile apps)."""
    from flask_bcrypt import check_password_hash as chk
    data = request.get_json() or {}
    user = User.query.filter_by(email=data.get('email', '')).first()
    if not user or not chk(user.password_hash, data.get('password', '')):
        return jsonify({'msg': 'Invalid credentials'}), 401
    token = create_access_token(identity={'id': user.id, 'role': user.role})
    return jsonify({'access_token': token, 'role': user.role}), 200

