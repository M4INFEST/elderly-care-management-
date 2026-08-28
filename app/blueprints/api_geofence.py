from flask import Blueprint, jsonify, request
from app.models.geofence import Geofence
from app.services.geofencing import check_geofence_status
from app.extensions import db

api_geofence_bp = Blueprint('api_geofence', __name__)


@api_geofence_bp.route('/status', methods=['GET'])
def get_geofence_status():
    patient_id = request.args.get('patient_id', 1, type=int)
    fence = Geofence.query.filter_by(patient_id=patient_id).first()
    if not fence:
        return jsonify({
            'address': 'Anna Nagar, Chennai, Tamil Nadu',
            'is_inside': True,
            'status': 'Safe at Home'
        }), 200
    res = check_geofence_status(
        fence.current_lat, fence.current_lng,
        fence.center_lat, fence.center_lng,
        fence.radius_meters
    )
    res['address'] = fence.address
    return jsonify(res), 200
