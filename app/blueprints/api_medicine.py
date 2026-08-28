from flask import Blueprint, jsonify, request
from app.models.medicine import Medicine
from app.extensions import db
from datetime import datetime
from app.services.elderguardian.drug_interaction_checker import check_full_medication_list

api_medicine_bp = Blueprint('api_medicine', __name__)


@api_medicine_bp.route('/schedule', methods=['GET'])
def get_schedule():
    patient_id = request.args.get('patient_id', 1, type=int)
    medicines = Medicine.query.filter_by(user_id=patient_id).all()
    return jsonify([m.to_dict() for m in medicines]), 200


@api_medicine_bp.route('/toggle/<int:med_id>', methods=['POST'])
def toggle_medicine(med_id):
    medicine = Medicine.query.get_or_404(med_id)
    data = request.get_json() or {}
    new_status = data.get('status', 'Taken')
    medicine.status = new_status
    if new_status == 'Taken':
        medicine.taken_at = datetime.utcnow()
    db.session.commit()

    # Re-run safety check on all current medications
    all_meds = Medicine.query.filter_by(user_id=medicine.user_id).all()
    med_names = [m.name for m in all_meds]
    interactions = check_full_medication_list(med_names, [])

    return jsonify({'status': 'success', 'medicine': medicine.to_dict(), 'interactions': interactions}), 200


@api_medicine_bp.route('/check-interactions', methods=['POST'])
def check_interactions():
    data = request.get_json() or {}
    medications = data.get('medications', [])
    conditions = data.get('conditions', [])
    result = check_full_medication_list(medications, conditions)
    return jsonify(result), 200
