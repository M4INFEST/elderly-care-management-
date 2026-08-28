"""
Phase 4.4 — Patient Report Export
GET /api/report/patient/<patient_id>
Returns a structured JSON report of the last 7 days of vitals, medicines, and alerts.
Accessible by doctors and caregivers only (role-scoped).
"""
from flask import Blueprint, jsonify, request, session
from datetime import datetime, timedelta
from app.models.user import User
from app.models.vitals import Vitals
from app.models.medicine import Medicine
from app.models.alert import Alert
from app.models.appointment import Appointment
from app.utils.decorators import api_login_required, api_role_required
from app.utils.scoping import assert_patient_access
from app.utils.audit import log_audit

api_report_bp = Blueprint('api_report', __name__)


@api_report_bp.route('/patient/<int:patient_id>', methods=['GET'])
@api_login_required
@api_role_required('doctor', 'clinician', 'caregiver')
def patient_report(patient_id):
    """
    Exportable 7-day patient report for doctors and caregivers.
    Includes patient profile, vitals history, medication compliance, and alerts.
    """
    # Query-level access check
    assert_patient_access(patient_id)

    days = int(request.args.get('days', 7))
    since = datetime.utcnow() - timedelta(days=days)

    patient = User.query.get_or_404(patient_id)
    vitals = Vitals.query.filter(
        Vitals.patient_id == patient_id,
        Vitals.timestamp >= since
    ).order_by(Vitals.timestamp.asc()).all()

    medicines = Medicine.query.filter_by(user_id=patient_id).all()
    taken = sum(1 for m in medicines if m.status == 'Taken')
    adherence_pct = round((taken / len(medicines)) * 100) if medicines else 100

    alerts = Alert.query.filter(
        Alert.user_id == patient_id,
        Alert.timestamp >= since
    ).order_by(Alert.timestamp.desc()).all()

    appointments = Appointment.query.filter(
        Appointment.patient_id == patient_id,
        Appointment.appointment_time >= since
    ).all()

    # Summary stats from vitals
    if vitals:
        avg_hr  = round(sum(v.heart_rate for v in vitals) / len(vitals), 1)
        avg_bp  = f"{round(sum(v.bp_systolic for v in vitals)/len(vitals))}/{round(sum(v.bp_diastolic for v in vitals)/len(vitals))}"
        avg_spo2 = round(sum(v.oxygen_level for v in vitals) / len(vitals), 1)
        avg_temp = round(sum(v.temperature for v in vitals) / len(vitals), 1)
        critical_count = sum(1 for a in alerts if a.priority == 'critical')
    else:
        avg_hr = avg_spo2 = avg_temp = None
        avg_bp = None
        critical_count = 0

    log_audit('EXPORT_PATIENT_REPORT', target_patient_id=patient_id)

    return jsonify({
        'report_generated_at': datetime.utcnow().isoformat(),
        'report_period_days': days,
        'patient': {
            'id': patient.id,
            'name': patient.name,
            'age': patient.age,
            'gender': patient.gender,
            'blood_group': patient.blood_group,
            'chronic_conditions': patient.chronic_conditions
        },
        'vitals_summary': {
            'total_readings': len(vitals),
            'average_heart_rate': avg_hr,
            'average_blood_pressure': avg_bp,
            'average_spo2': avg_spo2,
            'average_temperature': avg_temp,
        },
        'medication_compliance': {
            'total_medicines': len(medicines),
            'taken': taken,
            'missed': sum(1 for m in medicines if m.status == 'Missed'),
            'adherence_percent': adherence_pct,
            'medicines': [m.to_dict() for m in medicines]
        },
        'alerts': {
            'total': len(alerts),
            'critical': critical_count,
            'list': [a.to_dict() for a in alerts[:20]]  # last 20
        },
        'vitals_history': [v.to_dict() for v in vitals],
        'appointments': [a.to_dict() for a in appointments]
    }), 200
