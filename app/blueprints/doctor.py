from flask import Blueprint, render_template, session
from app.utils.decorators import login_required, role_required
from app.utils.audit import log_audit

doctor_bp = Blueprint('doctor', __name__, template_folder='../templates')


def get_sample_doctor():
    return {
        'name': session.get('user_name', 'Dr. Priya Sharma'),
        'specialty': 'Cardiologist',
        'hospital': 'Apollo Hospitals, Chennai',
        'reg_no': '12345',
        'available': True
    }


def get_kpis():
    return {
        'total_patients': 248,
        'new_this_week': 12,
        'critical_patients': 11,
        'high_risk': 27,
        'stable_patients': 210,
        'today_appointments': 18,
        'upcoming_today': 5,
        'consultations': 96,
        'consultations_growth': '+18%'
    }


def get_patients_table():
    return [
        {
            'id': 'CC1234',
            'name': 'Ramesh Kumar',
            'age_gender': '68 / Male',
            'health_score': 85,
            'risk_level': 'High',
            'risk_badge': 'badge-danger',
            'hr': 72,
            'bp': '120/80',
            'spo2': '98%',
            'last_update': '2 min ago',
            'selected': True
        },
        {
            'id': 'CC1255',
            'name': 'Lakshmi Narayanan',
            'age_gender': '65 / Female',
            'health_score': 72,
            'risk_level': 'Medium',
            'risk_badge': 'badge-warning',
            'hr': 82,
            'bp': '130/85',
            'spo2': '96%',
            'last_update': '5 min ago',
            'selected': False
        },
        {
            'id': 'CC1236',
            'name': 'S. Aravind',
            'age_gender': '71 / Male',
            'health_score': 90,
            'risk_level': 'Low',
            'risk_badge': 'badge-success',
            'hr': 68,
            'bp': '118/78',
            'spo2': '99%',
            'last_update': '1 min ago',
            'selected': False
        },
        {
            'id': 'CC1237',
            'name': 'Meena Krishnan',
            'age_gender': '63 / Female',
            'health_score': 60,
            'risk_level': 'High',
            'risk_badge': 'badge-danger',
            'hr': 91,
            'bp': '142/90',
            'spo2': '94%',
            'last_update': '3 min ago',
            'selected': False
        },
        {
            'id': 'CC1238',
            'name': 'Gopalakrishnan',
            'age_gender': '75 / Male',
            'health_score': 48,
            'risk_level': 'Critical',
            'risk_badge': 'badge-danger',
            'hr': 104,
            'bp': '160/100',
            'spo2': '90%',
            'last_update': 'Just now',
            'selected': False
        }
    ]


def get_selected_patient():
    return {
        'name': 'Ramesh Kumar',
        'id': 'CC1234',
        'age': 68,
        'gender': 'Male',
        'phone': '+91 96765 43210',
        'blood_group': 'O+',
        'conditions': 'Hypertension, Diabetes',
        'primary_doctor': 'Dr. Priya Sharma',
        'last_visit': '02 May 2024',
        'vitals': {
            'hr': 72,
            'bp': '120/80',
            'spo2': '98%',
            'temp': '36.6 °C',
            'resp': '18 /min',
            'sugar': '110 mg/dL'
        },
        'adherence': {
            'score': 82,
            'taken': 23,
            'missed': 3,
            'pending': 2
        },
        'location': 'Anna Nagar, Chennai • At Home'
    }


def get_doctor_alerts():
    return [
        {'name': 'Ramesh Kumar', 'detail': 'High BP • 160/100 mmHg', 'time': 'Just now', 'type': 'critical'},
        {'name': 'Meena Krishnan', 'detail': 'Irregular Heart Rate', 'time': '2 min ago', 'type': 'warning'},
        {'name': 'Gopalakrishnan', 'detail': 'SOS Activated', 'time': '5 min ago', 'type': 'critical'},
        {'name': 'Lakshmi Narayanan', 'detail': 'Medicine Missed', 'time': '10 min ago', 'type': 'info'},
        {'name': 'S. Aravind', 'detail': 'Low Water Intake', 'time': '20 min ago', 'type': 'info'}
    ]


def get_upcoming_appointments():
    return [
        {'time': '10:00 AM', 'patient': 'Ramesh Kumar', 'type': 'Follow-up Consultation'},
        {'time': '10:30 AM', 'patient': 'Lakshmi Narayanan', 'type': 'Routine Checkup'},
        {'time': '11:00 AM', 'patient': 'Meena Krishnan', 'type': 'Cardiac Evaluation'},
        {'time': '11:30 AM', 'patient': 'Gopalakrishnan', 'type': 'Post Treatment Review'},
        {'time': '12:00 PM', 'patient': 'S. Aravind', 'type': 'Diabetes Follow-up'}
    ]


@doctor_bp.route('/dashboard')
@login_required
@role_required('doctor', 'clinician')
def dashboard():
    doctor = get_sample_doctor()
    kpis = get_kpis()
    patients = get_patients_table()
    patient = get_selected_patient()
    alerts = get_doctor_alerts()
    appointments = get_upcoming_appointments()
    log_audit('VIEW_DOCTOR_DASHBOARD')
    return render_template(
        'doctor/dashboard.html',
        doctor=doctor,
        kpis=kpis,
        patients=patients,
        patient=patient,
        alerts=alerts,
        appointments=appointments,
        active_role='doctor'
    )


@doctor_bp.route('/patient_record')
@login_required
@role_required('doctor', 'clinician')
def patient_record():
    return dashboard()

