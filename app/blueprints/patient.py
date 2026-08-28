"""
Patient blueprint — Phase 1.6
All routes protected by @login_required + @role_required('patient').
Data is fetched from the DB scoped to session['user_id'].
"""
from flask import Blueprint, render_template, session
from app.utils.decorators import login_required, role_required
from app.utils.audit import log_audit
from app.models.user import User
from app.models.vitals import Vitals
from app.models.medicine import Medicine
from app.models.alert import Alert

patient_bp = Blueprint('patient', __name__, template_folder='../templates')


@patient_bp.route('/home')
@login_required
@role_required('patient')
def home():
    patient_id = session['user_id']
    log_audit('VIEW_PATIENT_HOME', target_patient_id=patient_id)

    # Real DB queries — scoped to this patient only
    user = User.query.get(patient_id)
    latest_vitals = Vitals.query.filter_by(patient_id=patient_id).order_by(Vitals.timestamp.desc()).first()
    medicines = Medicine.query.filter_by(user_id=patient_id).all()
    recent_alerts = Alert.query.filter_by(user_id=patient_id, resolved=False).order_by(Alert.timestamp.desc()).limit(5).all()

    # Build patient dict from real data
    patient = {
        'name': user.name if user else 'Patient',
        'age': user.age or 68,
        'gender': user.gender or 'Unknown',
        'email': user.email,
        'phone': user.phone or '',
        'blood_group': user.blood_group or '',
        'conditions': user.chronic_conditions or '',
        'health_score': 85,  # Calculated score — Phase 4 will wire in NEWS2
        'medicine_adherence': _calc_adherence(medicines),
        'date': _today_string(),
        'profile_message': _status_message(latest_vitals)
    }

    vitals = latest_vitals.to_dict() if latest_vitals else _fallback_vitals()

    return render_template(
        'patient/home.html',
        patient=patient,
        medicines=[m.to_dict() for m in medicines],
        vitals=vitals,
        alerts=[a.to_dict() for a in recent_alerts],
        active_role='patient'
    )


@patient_bp.route('/medicines')
@login_required
@role_required('patient')
def medicines():
    return home()


@patient_bp.route('/health')
@login_required
@role_required('patient')
def health():
    return home()


@patient_bp.route('/more')
@login_required
@role_required('patient')
def more():
    return home()


# ── helpers ──────────────────────────────────────────────────────────

def _calc_adherence(medicines):
    if not medicines:
        return 100
    taken = sum(1 for m in medicines if m.status == 'Taken')
    return round((taken / len(medicines)) * 100)


def _today_string():
    from datetime import datetime
    return datetime.now().strftime('%A, %d %B %Y')


def _status_message(vitals):
    if not vitals:
        return 'No vitals recorded yet. Connect your wearable device.'
    if vitals.oxygen_level < 93 or vitals.heart_rate > 110:
        return 'Some vitals need attention. Please check your readings.'
    return 'Your vitals are stable and your latest readings look good.'


def _fallback_vitals():
    return {
        'heart_rate': '--',
        'blood_pressure': '--/--',
        'oxygen_level': '--',
        'temperature': '--',
        'respiratory_rate': '--',
        'steps': '--',
        'water_glasses': '--'
    }


