"""
CareCompanion Emergency SOS & Fall Detection Service
Manages real-time emergency triggers and WebSocket alert broadcasting.
"""
from app.extensions import db, socketio
from app.models.alert import Alert
from datetime import datetime


def trigger_emergency_sos(patient_id: int, message: str = "Emergency SOS button triggered") -> dict:
    """
    Creates an emergency alert record and broadcasts a WebSocket notification.
    """
    alert = Alert(
        user_id=patient_id,
        title="Emergency SOS Activated",
        alert_type="emergency",
        detail=message,
        priority="critical",
        timestamp=datetime.utcnow(),
        resolved=False
    )
    db.session.add(alert)
    db.session.commit()

    alert_payload = alert.to_dict()

    # Broadcast to all connected WebSockets (caregivers, doctors, emergency portal)
    try:
        socketio.emit('emergency_alert', alert_payload)
    except Exception as e:
        print(f"[WebSocket Error] Could not emit alert: {e}")

    return {
        'status': 'success',
        'msg': 'Emergency alert broadcasted successfully',
        'alert': alert_payload
    }
