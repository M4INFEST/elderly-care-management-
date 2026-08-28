from flask import Blueprint, jsonify, request
from app.services.emergency_detection import trigger_emergency_sos
from app.models.alert import Alert
from app.extensions import db

api_emergency_bp = Blueprint('api_emergency', __name__)


@api_emergency_bp.route('/sos', methods=['POST'])
def handle_sos():
    data = request.get_json() or {}
    patient_id = data.get('patient_id', 1)
    message = data.get('message', 'Emergency SOS button triggered')
    result = trigger_emergency_sos(patient_id, message)
    return jsonify(result), 200


@api_emergency_bp.route('/resolve/<int:alert_id>', methods=['POST'])
def resolve_alert(alert_id):
    alert = Alert.query.get_or_404(alert_id)
    alert.resolved = True
    db.session.commit()
    return jsonify({'status': 'success', 'msg': 'Alert resolved', 'alert_id': alert_id}), 200
