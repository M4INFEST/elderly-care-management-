from app.extensions import db
from datetime import datetime


class Vitals(db.Model):
    __tablename__ = 'vitals'

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    heart_rate = db.Column(db.Integer, nullable=False, default=72)
    bp_systolic = db.Column(db.Integer, nullable=False, default=120)
    bp_diastolic = db.Column(db.Integer, nullable=False, default=80)
    oxygen_level = db.Column(db.Integer, nullable=False, default=98)
    temperature = db.Column(db.Float, nullable=False, default=36.6)
    respiratory_rate = db.Column(db.Integer, nullable=True, default=18)
    blood_sugar = db.Column(db.Integer, nullable=True, default=110)
    steps = db.Column(db.Integer, nullable=True, default=4532)
    sleep_minutes = db.Column(db.Integer, nullable=True, default=435)  # 7h 15m
    water_glasses = db.Column(db.Integer, nullable=True, default=6)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'heart_rate': self.heart_rate,
            'blood_pressure': f"{self.bp_systolic}/{self.bp_diastolic}",
            'oxygen_level': self.oxygen_level,
            'temperature': self.temperature,
            'respiratory_rate': self.respiratory_rate,
            'blood_sugar': self.blood_sugar,
            'steps': self.steps,
            'sleep': f"{self.sleep_minutes // 60}h {self.sleep_minutes % 60}m",
            'water_glasses': self.water_glasses,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }
