from flask import Blueprint, render_template, session
from app.utils.decorators import login_required, role_required
from app.utils.audit import log_audit
from app.utils.scoping import get_scoped_patient_id
from app.models.user import User
from app.models.vitals import Vitals
from app.models.medicine import Medicine
from app.models.alert import Alert
from app.models.appointment import Appointment

caregiver_bp = Blueprint('caregiver', __name__, template_folder='../templates')


def get_sample_caregiver():
    return {
        'name': session.get('user_name', 'Priya Sharma'),
        'role': 'Daughter & Caretaker',
        'patients_connected': 14,
        'last_sync': 'Just now'
    }


def get_patient_data():
    return {
        'name': 'Ramesh Kumar',
        'age': 68,
        'gender': 'Male',
        'relation': 'My Father',
        'status': 'Safe at Home',
        'last_updated': 'Just now',
        'health_score': 85,
        'medicine_taken': '2/3',
        'water_glasses': '6/8',
        'steps': '4,532',
        'sleep': '7h 15m',
        'mood': 'Good'
    }


def get_vitals_overview():
    return [
        {'id': 'hr', 'label': 'Heart Rate', 'value': '72', 'unit': 'bpm', 'status': 'Normal', 'change': 'vs yesterday ↑ 2 bpm', 'color': '#ef4444'},
        {'id': 'bp', 'label': 'Blood Pressure', 'value': '120/80', 'unit': 'mmHg', 'status': 'Normal', 'change': 'vs yesterday ↓ 5 mmHg', 'color': '#3b82f6'},
        {'id': 'spo2', 'label': 'SpO₂', 'value': '98%', 'unit': '', 'status': 'Normal', 'change': 'vs yesterday ↑ 1%', 'color': '#8b5cf6'},
        {'id': 'temp', 'label': 'Temperature', 'value': '36.6', 'unit': '°C', 'status': 'Normal', 'change': 'vs yesterday ↓ 0.2 °C', 'color': '#f59e0b'},
        {'id': 'sleep', 'label': 'Sleep Score', 'value': '7h 15m', 'unit': '', 'status': 'Good', 'change': 'vs yesterday ↑ 30m', 'color': '#6366f1'},
        {'id': 'steps', 'label': 'Steps', 'value': '4,532', 'unit': '', 'status': 'Good', 'change': 'vs yesterday ↑ 632', 'color': '#10b981'},
        {'id': 'water', 'label': 'Water Intake', 'value': '6 / 8', 'unit': 'Glasses', 'status': 'Good', 'glasses_filled': 6, 'glasses_total': 8, 'color': '#06b6d4'}
    ]


def get_today_compliance():
    return {
        'medicines': [
            {'time': '09:00 AM', 'name': 'Metformin 500mg', 'status': 'Taken', 'badge_class': 'badge-success'},
            {'time': '02:00 PM', 'name': 'Vitamin D3 1000 IU', 'status': 'Missed', 'badge_class': 'badge-danger'},
            {'time': '08:00 PM', 'name': 'Atorvastatin 10mg', 'status': 'Upcoming', 'badge_class': 'badge-primary'}
        ],
        'water_pct': 75,
        'water_current': 6,
        'water_total': 8,
        'steps_current': 4532,
        'steps_target': 6000,
        'steps_pct': 75
    }


def get_appointments():
    return [
        {'doctor': 'Dr. Priya Sharma', 'specialty': 'Cardiologist', 'datetime': '20 May 2024 • 11:00 AM', 'avatar': 'P'},
        {'doctor': 'Dr. Suresh Babu', 'specialty': 'General Physician', 'datetime': '28 May 2024 • 09:30 AM', 'avatar': 'S'},
        {'doctor': 'Eye Checkup', 'specialty': 'Sankara Nethralaya', 'datetime': '05 Jun 2024 • 03:00 PM', 'avatar': 'E'}
    ]


def get_alerts():
    return [
        {'title': 'Medicine Missed', 'detail': 'Lakshmi', 'time': 'Today, 02:00 PM', 'type': 'warning', 'icon': '💊'},
        {'title': 'Low Water Intake', 'detail': 'Ramesh Kumar', 'time': 'Today, 10:00 AM', 'type': 'info', 'icon': '💧'},
        {'title': 'Good Sleep', 'detail': '7h 15m recorded', 'time': 'Yesterday, 07:15 AM', 'type': 'success', 'icon': '🌙'}
    ]


def get_family_circle():
    return [
        {'name': 'Priya Sharma (You)', 'role': 'Daughter', 'online': True},
        {'name': 'Arun Sharma', 'role': 'Son', 'online': True},
        {'name': 'Meena Sharma', 'role': 'Wife', 'online': False}
    ]


@caregiver_bp.route('/dashboard')
@login_required
@role_required('caregiver')
def dashboard():
    caregiver = get_sample_caregiver()
    patient = get_patient_data()
    vitals = get_vitals_overview()
    compliance = get_today_compliance()
    appointments = get_appointments()
    alerts = get_alerts()
    family = get_family_circle()
    log_audit('VIEW_CAREGIVER_DASHBOARD', target_patient_id=None)
    return render_template(
        'caregiver/dashboard.html',
        caregiver=caregiver,
        patient=patient,
        vitals=vitals,
        compliance=compliance,
        appointments=appointments,
        alerts=alerts,
        family=family,
        active_role='caregiver'
    )


@caregiver_bp.route('/vitals_trends')
@login_required
@role_required('caregiver')
def vitals_trends():
    return dashboard()


@caregiver_bp.route('/reports')
@login_required
@role_required('caregiver')
def reports():
    return dashboard()


@caregiver_bp.route('/alerts')
@login_required
@role_required('caregiver')
def alerts():
    return dashboard()


@caregiver_bp.route('/geofence_map')
@login_required
@role_required('caregiver')
def geofence_map():
    return dashboard()


@caregiver_bp.route('/settings')
@login_required
@role_required('caregiver')
def settings():
    return dashboard()

