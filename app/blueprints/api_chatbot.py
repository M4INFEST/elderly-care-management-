from flask import Blueprint, jsonify, request
from app.services.chatbot import generate_ai_response

api_chatbot_bp = Blueprint('api_chatbot', __name__)


@api_chatbot_bp.route('/chat', methods=['POST'])
def chat():
    data = request.get_json() or {}
    query = data.get('query', '')
    role = data.get('role', 'patient')
    patient_name = data.get('patient_name', 'Ramesh Kumar')

    response = generate_ai_response(query, role=role, patient_name=patient_name)
    return jsonify(response), 200
