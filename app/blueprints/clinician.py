import random
from flask import Blueprint, render_template, redirect, url_for, session


clinician_bp = Blueprint('clinician', __name__, template_folder='../templates')


# Placeholder clinician sample data. Replace with real clinician patient records later.

def require_clinician_role():
    if session.get('user_role') != 'clinician':
        return redirect(url_for('auth.login'))


def get_sample_patient_record():
    return {
        'name': 'Ramesh Kumar',
        'age': 68,
        'blood_group': 'O+',
        'allergies': 'None',
        'conditions': 'Hypertension, Type 2 Diabetes',
        'emergency_contact': '+91 98765 43210'
    }


def get_sample_vitals():
    return {
        'heart_rate': random.randint(70, 78),
        'blood_pressure': f"{random.randint(118, 126)}/{random.randint(74, 82)}",
        'oxygen': random.randint(96, 99),
        'history': [
            {'date': 'May 16', 'heart_rate': 72, 'bp': '120/80', 'spo2': '98%', 'status': 'Normal'},
            {'date': 'May 15', 'heart_rate': 76, 'bp': '122/82', 'spo2': '97%', 'status': 'Normal'},
            {'date': 'May 14', 'heart_rate': 79, 'bp': '126/84', 'spo2': '96%', 'status': 'Caution'}
        ]
    }


@clinician_bp.route('/patient_record')
def patient_record():
    if require_clinician_role():
        return require_clinician_role()
    patient = get_sample_patient_record()
    vitals = get_sample_vitals()
    return render_template('clinician/patient_record.html', patient=patient, vitals=vitals)
