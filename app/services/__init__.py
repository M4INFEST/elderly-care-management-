from flask import Flask
from app.config import Config
from app.extensions import db, jwt, bcrypt, socketio, limiter


def create_app():
    app = Flask(
        __name__,
        template_folder='../templates',
        static_folder='../static',
        static_url_path='/static'
    )
    app.config.from_object(Config)

    # Init extensions
    db.init_app(app)
    jwt.init_app(app)
    bcrypt.init_app(app)
    socketio.init_app(app)
    limiter.init_app(app)  # Phase 5.2: Rate limiter

    # Register Blueprints
    from app.blueprints.auth import auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')

    from app.blueprints.patient import patient_bp
    app.register_blueprint(patient_bp, url_prefix='/patient')

    from app.blueprints.caregiver import caregiver_bp
    app.register_blueprint(caregiver_bp, url_prefix='/caregiver')

    from app.blueprints.clinician import clinician_bp
    app.register_blueprint(clinician_bp, url_prefix='/clinician')

    from app.blueprints.doctor import doctor_bp
    app.register_blueprint(doctor_bp, url_prefix='/doctor')

    from app.blueprints.api_vitals import api_vitals_bp
    app.register_blueprint(api_vitals_bp, url_prefix='/api/vitals')

    from app.blueprints.api_emergency import api_emergency_bp
    app.register_blueprint(api_emergency_bp, url_prefix='/api/emergency')

    from app.blueprints.api_medicine import api_medicine_bp
    app.register_blueprint(api_medicine_bp, url_prefix='/api/medicine')

    from app.blueprints.api_geofence import api_geofence_bp
    app.register_blueprint(api_geofence_bp, url_prefix='/api/geofence')

    from app.blueprints.api_chatbot import api_chatbot_bp
    app.register_blueprint(api_chatbot_bp, url_prefix='/api/chatbot')

    from app.blueprints.api_fall_detection import api_fall_detection_bp
    app.register_blueprint(api_fall_detection_bp, url_prefix='/api/fall-detection')

    from app.blueprints.api_alerts import api_alerts_bp
    app.register_blueprint(api_alerts_bp, url_prefix='/api/alerts')

    from app.blueprints.api_report import api_report_bp
    app.register_blueprint(api_report_bp, url_prefix='/api/report')

    # Home route
    @app.route('/')
    def landing():
        from flask import render_template
        return render_template('landing.html')

    # --- Phase 1.5: Make sessions permanent so lifetime is enforced ---
    @app.before_request
    def make_session_permanent():
        from flask import session
        session.permanent = True

    # --- Phase 1: RBAC Error Handlers ---
    @app.errorhandler(403)
    def forbidden(e):
        from flask import render_template, session
        role = session.get('user_role', '')
        return render_template('errors/403.html', role=role), 403

    @app.errorhandler(401)
    def unauthorized(e):
        from flask import redirect, url_for
        return redirect(url_for('auth.login_caregiver'))

    @app.context_processor
    def inject_user():
        from flask import session
        return {
            'is_authenticated': 'user_id' in session,
            'current_user': {
                'name': session.get('user_name'),
                'email': session.get('user_email'),
                'role': session.get('user_role')
            },
            'active_role': session.get('user_role', '')
        }

    # Import models so SQLAlchemy knows all table metadata
    from app.models import user, vitals, medicine, alert, appointment, geofence, lab_report, audit_log

    # Create all DB tables automatically
    with app.app_context():
        db.create_all()

    # Phase 3.2: Start alert escalation background scheduler
    try:
        from app.services.alert_escalation import start_escalation_scheduler
        start_escalation_scheduler(app)
    except Exception as e:
        print(f'[Scheduler Warning] Could not start escalation scheduler: {e}')

    return app