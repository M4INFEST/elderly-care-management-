"""
CareCompanion Notification & Reminder Dispatch Service
"""

def get_daily_health_tip() -> dict:
    return {
        'title': 'Daily Health Tip',
        'tip': 'A 10-minute walk in the morning can improve your loved one\'s mood and heart health.',
        'author': 'CareCompanion AI'
    }


def send_medication_reminder(patient_name: str, med_name: str, med_time: str) -> dict:
    return {
        'status': 'sent',
        'type': 'medication_reminder',
        'recipient': patient_name,
        'message': f"Reminder: It's time to take {med_name} at {med_time}."
    }
