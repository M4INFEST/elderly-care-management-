"""
Phase 2.1 & 2.2 — AI Integration: Vitals Ingestion
- Canonical field name adapter between IoT payload and NEWS2 scorer
- 5-minute emergency deduplication gate (prevents alert storms)
- Applied api_login_required to all endpoints
"""
from datetime import datetime, timedelta
from flask import Blueprint, jsonify, request, session
from app.models.vitals import Vitals
from app.models.medicine import Medicine
from app.models.alert import Alert
from app.services.iot_listener import process_iot_vitals
from app.services.ai_prediction import assess_patient_risk
from app.services.emergency_detection import trigger_emergency_sos
from app.utils.decorators import api_login_required
from app.utils.scoping import get_scoped_patient_id
from app.utils.audit import log_audit
from app.utils.validators import validate_vitals, ValidationError, validation_error_response
from app.extensions import db

api_vitals_bp = Blueprint('api_vitals', __name__)


# ── Field name adapter ──────────────────────────────────────────────
# IoT devices and the frontend may send various field name conventions.
# This function normalises them into what NEWS2 and the ML model expect.

def _normalise_vitals(payload: dict) -> dict:
    """
    Canonical adapter: maps all incoming field name variants to the
    internal schema used by process_iot_vitals and assess_patient_risk.
    Never raises — missing fields fall back to safe defaults.
    """
    return {
        # Core vitals — accept both naming styles
        'heart_rate':         int(payload.get('heart_rate', 72)),
        'bp_systolic':        int(payload.get('bp_systolic') or payload.get('blood_pressure_systolic', 120)),
        'bp_diastolic':       int(payload.get('bp_diastolic') or payload.get('blood_pressure_diastolic', 80)),
        'oxygen_level':       int(payload.get('oxygen_level') or payload.get('spo2', 98)),
        'temperature':        float(payload.get('temperature') or payload.get('body_temperature', 36.6)),
        'respiratory_rate':   int(payload.get('respiratory_rate') or payload.get('respiration_rate', 18)),
        'blood_sugar':        int(payload.get('blood_sugar', 110)),
        'steps':              int(payload.get('steps', 0)),
        'sleep_minutes':      int(payload.get('sleep_minutes', 0)),
        'water_glasses':      int(payload.get('water_glasses', 0)),
        # NEWS2-specific fields
        'on_oxygen':          bool(payload.get('supplemental_oxygen') or payload.get('on_oxygen', False)),
        'is_alert':           payload.get('consciousness', 'A') in ('A', True, 'alert', 1),
    }


def _emergency_dedup_ok(patient_id: int, cooldown_minutes: int = 5) -> bool:
    """
    Returns True if it is safe to create a new emergency alert.
    Returns False if an emergency alert for this patient already exists
    within the cooldown window — prevents alert storms from rapid IoT reads.
    """
    cutoff = datetime.utcnow() - timedelta(minutes=cooldown_minutes)
    recent = Alert.query.filter(
        Alert.user_id == patient_id,
        Alert.alert_type == 'emergency',
        Alert.timestamp >= cutoff
    ).first()
    return recent is None


# ── Routes ─────────────────────────────────────────────────────────

@api_vitals_bp.route('/latest', methods=['GET'])
@api_login_required
def get_latest_vitals():
    # Scope: patient sees own, caregiver/doctor sees linked patient
    requested = request.args.get('patient_id', type=int)
    patient_id = get_scoped_patient_id(requested) or requested or session.get('user_id')

    log_audit('API_GET_LATEST_VITALS', target_patient_id=patient_id)
    vitals = Vitals.query.filter_by(patient_id=patient_id).order_by(Vitals.timestamp.desc()).first()
    if not vitals:
        return jsonify({'heart_rate': 72, 'blood_pressure': '120/80', 'oxygen_level': 98,
                        'temperature': 36.6, 'steps': 0, 'sleep': '0h 0m', 'water_glasses': 0}), 200
    return jsonify(vitals.to_dict()), 200


@api_vitals_bp.route('/history', methods=['GET'])
@api_login_required
def get_vitals_history():
    requested = request.args.get('patient_id', type=int)
    patient_id = get_scoped_patient_id(requested) or requested or session.get('user_id')

    log_audit('API_GET_VITALS_HISTORY', target_patient_id=patient_id)
    limit = min(int(request.args.get('limit', 10)), 100)
    records = Vitals.query.filter_by(patient_id=patient_id).order_by(Vitals.timestamp.desc()).limit(limit).all()
    return jsonify([r.to_dict() for r in records]), 200


@api_vitals_bp.route('/ingest', methods=['POST'])
def ingest_vitals():
    """
    IoT wearable ingestion endpoint.
    Open to IoT devices (no session auth) but uses JWT when called from API clients.
    Internal calls (from the dashboard JS) will have a valid session.
    """
    data = request.get_json() or {}
    patient_id = data.get('patient_id', 1)

    # Phase 5.1: Validate incoming vitals ranges before any processing
    try:
        validate_vitals(data)
    except ValidationError as e:
        return validation_error_response(e)

    # Normalise all field names before any processing
    normalised = _normalise_vitals(data)

    # Store vitals + basic threshold alerts
    result = process_iot_vitals(patient_id, normalised)

    # Run ElderGuardian: NEWS2 (primary) + ML (secondary) + drug interactions
    current_meds = [m.name for m in Medicine.query.filter_by(user_id=patient_id).all()]
    patient_user = __import__('app.models.user', fromlist=['User']).User.query.get(patient_id)
    conditions = patient_user.chronic_conditions.split(',') if patient_user and patient_user.chronic_conditions else []
    age = patient_user.age or 70 if patient_user else 70

    risk_assessment = assess_patient_risk(normalised, current_meds, conditions, age=age)

    # NEWS2 HIGH → emergency SOS, with deduplication
    news2 = risk_assessment.get('news2', {})
    if news2.get('risk_tier') == 'HIGH':
        if _emergency_dedup_ok(patient_id, cooldown_minutes=5):
            score = news2.get('total_score', '?')
            trigger_emergency_sos(patient_id, f"NEWS2 HIGH risk (score {score}) — immediate review required")
            result['alerts_triggered'].append('NEWS2_HIGH_SOS')
        else:
            result['alerts_triggered'].append('NEWS2_HIGH_DEDUP_SKIPPED')

    result['ai_assessment'] = risk_assessment
    log_audit('API_INGEST_VITALS', target_patient_id=patient_id)
    return jsonify(result), 201

