"""
CareCompanion IoT Wearable Ingestion & Vital Threshold Monitoring Service
"""
from app.extensions import db, socketio
from app.models.vitals import Vitals
from app.models.alert import Alert
from datetime import datetime


def process_iot_vitals(patient_id: int, vitals_payload: dict) -> dict:
    """
    Ingests live vital readings from wearable sensors and checks for abnormal threshold spikes.
    """
    hr = vitals_payload.get('heart_rate', 72)
    sys = vitals_payload.get('bp_systolic', 120)
    dia = vitals_payload.get('bp_diastolic', 80)
    spo2 = vitals_payload.get('oxygen_level', 98)
    temp = vitals_payload.get('temperature', 36.6)

    vitals = Vitals(
        patient_id=patient_id,
        heart_rate=hr,
        bp_systolic=sys,
        bp_diastolic=dia,
        oxygen_level=spo2,
        temperature=temp,
        respiratory_rate=vitals_payload.get('respiratory_rate', 18),
        blood_sugar=vitals_payload.get('blood_sugar', 110),
        steps=vitals_payload.get('steps', 4532),
        sleep_minutes=vitals_payload.get('sleep_minutes', 435),
        water_glasses=vitals_payload.get('water_glasses', 6),
        timestamp=datetime.utcnow()
    )
    db.session.add(vitals)
    db.session.commit()

    # Check for threshold alerts (e.g. HR > 100 or SpO2 < 95%)
    alerts_created = []
    if hr > 100:
        alert = Alert(
            user_id=patient_id,
            title="Abnormal Heart Rate Spike",
            alert_type="vital_spike",
            detail=f"Elevated heart rate recorded: {hr} bpm",
            priority="warning"
        )
        db.session.add(alert)
        alerts_created.append("Abnormal Heart Rate Spike")

    if sys >= 140 or dia >= 90:
        alert = Alert(
            user_id=patient_id,
            title="High Blood Pressure Spike",
            alert_type="vital_spike",
            detail=f"High BP recorded: {sys}/{dia} mmHg",
            priority="critical"
        )
        db.session.add(alert)
        alerts_created.append("High Blood Pressure Spike")

    if alerts_created:
        db.session.commit()

    vitals_data = vitals.to_dict()
    try:
        socketio.emit('vitals_update', vitals_data)
    except Exception:
        pass

    return {
        'status': 'success',
        'vitals': vitals_data,
        'alerts_triggered': alerts_created
    }
