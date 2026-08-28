"""
CareCompanion AI Chatbot & Clinical Assistant Service
Provides context-aware responses to patient, caregiver, and doctor queries.
"""

def generate_ai_response(query: str, role: str = 'patient', patient_name: str = 'Ramesh Kumar') -> dict:
    query_lower = query.lower()

    if 'worried' in query_lower or 'worry' in query_lower:
        return {
            'text': f"There is no immediate cause for worry for {patient_name}. His vitals (Heart Rate: 72 bpm, SpO₂: 98%) are stable. Just ensure he takes his afternoon medication.",
            'action': 'none',
            'suggested_actions': ['Call Doctor', 'Send Reminder']
        }

    if 'water' in query_lower or 'drink' in query_lower or 'hydration' in query_lower:
        return {
            'text': f"{patient_name} has consumed 6 out of 8 glasses of water today (75% of goal). Offer him a glass of warm water or herbal tea in the evening.",
            'action': 'water_reminder',
            'suggested_actions': ['Log Water Glass', 'Set Reminder']
        }

    if 'video' in query_lower or 'call' in query_lower:
        return {
            'text': f"The best time for a video call with {patient_name} is around 05:00 PM after his evening tea and rest.",
            'action': 'schedule_call',
            'suggested_actions': ['Start Video Call', 'Schedule Reminder']
        }

    if 'medicine' in query_lower or 'medication' in query_lower or 'dose' in query_lower:
        return {
            'text': f"{patient_name}'s next medicine is Vitamin D3 1000 IU scheduled for 12:00 PM (After lunch).",
            'action': 'medicine_check',
            'suggested_actions': ['Mark as Taken', 'View Schedule']
        }

    if 'bp' in query_lower or 'pressure' in query_lower:
        return {
            'text': f"{patient_name}'s blood pressure was recorded at 120/80 mmHg today, which is in the normal target range.",
            'action': 'vitals_check',
            'suggested_actions': ['View BP Trend', 'Log Vitals']
        }

    # Default friendly AI greeting response
    return {
        'text': f"Hello! I am monitoring {patient_name}'s health status. All vitals are within normal range. How else can I assist you today?",
        'action': 'general',
        'suggested_actions': ['Check Vitals', 'View Reports', 'Medication Status']
    }
