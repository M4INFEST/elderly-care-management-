"""
Phase 3.2 — Alert Acknowledgement API
Allows caregivers/doctors to acknowledge alerts via the UI.
Acknowledged alerts are excluded from escalation.
"""
from datetime import datetime
from flask import Blueprint, jsonify, request, session
from app.models.alert import Alert
from app.extensions import db
from app.utils.decorators import api_login_required, api_role_required
from app.utils.audit import log_audit

api_alerts_bp = Blueprint('api_alerts', __name__)


@api_alerts_bp.route('/list', methods=['GET'])
@api_login_required
def list_alerts():
    """Returns unresolved alerts scoped to the authenticated user's patients."""
    from app.utils.scoping import get_scoped_patient_id
    patient_id = request.args.get('patient_id', type=int)
    try:
        patient_id = get_scoped_patient_id(patient_id) or patient_id or session.get('user_id')
    except Exception:
        patient_id = session.get('user_id')

    alerts = Alert.query.filter_by(
        user_id=patient_id, resolved=False
    ).order_by(Alert.timestamp.desc()).limit(50).all()

    log_audit('API_LIST_ALERTS', target_patient_id=patient_id)
    return jsonify([a.to_dict() for a in alerts]), 200


@api_alerts_bp.route('/acknowledge/<int:alert_id>', methods=['POST'])
@api_login_required
@api_role_required('caregiver', 'doctor', 'clinician')
def acknowledge_alert(alert_id):
    """
    Marks an alert as acknowledged by the current user.
    Acknowledged alerts are excluded from the 15-minute escalation check.
    """
    alert = Alert.query.get_or_404(alert_id)
    actor_id = session.get('user_id')

    alert.acknowledged_by = actor_id
    alert.acknowledged_at = datetime.utcnow()
    db.session.commit()

    log_audit('API_ACKNOWLEDGE_ALERT', target_patient_id=alert.user_id)
    return jsonify({'status': 'acknowledged', 'alert': alert.to_dict()}), 200


@api_alerts_bp.route('/resolve/<int:alert_id>', methods=['POST'])
@api_login_required
@api_role_required('caregiver', 'doctor', 'clinician')
def resolve_alert(alert_id):
    """Marks an alert as fully resolved — removes it from the active list."""
    alert = Alert.query.get_or_404(alert_id)
    alert.resolved = True
    if not alert.acknowledged_by:
        alert.acknowledged_by = session.get('user_id')
        alert.acknowledged_at = datetime.utcnow()
    db.session.commit()

    log_audit('API_RESOLVE_ALERT', target_patient_id=alert.user_id)
    return jsonify({'status': 'resolved', 'alert': alert.to_dict()}), 200
