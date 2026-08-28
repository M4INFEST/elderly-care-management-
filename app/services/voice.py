"""
CareCompanion Voice Assistant Intent Parser
"""
from app.services.chatbot import generate_ai_response


def parse_voice_command(transcript: str, patient_name: str = 'Ramesh Kumar') -> dict:
    if not transcript:
        return {'status': 'error', 'message': 'Empty audio transcript'}

    ai_reply = generate_ai_response(transcript, role='patient', patient_name=patient_name)
    return {
        'status': 'success',
        'transcript': transcript,
        'response_text': ai_reply['text'],
        'action': ai_reply.get('action')
    }
