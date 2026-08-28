from app.extensions import db
from datetime import datetime


class Appointment(db.Model):
    __tablename__ = 'appointments'

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    doctor_name = db.Column(db.String(100), nullable=False)
    specialty = db.Column(db.String(100), nullable=False)
    appointment_time = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), default='Upcoming')  # 'Upcoming', 'Completed', 'Cancelled'
    notes = db.Column(db.String(255), nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'doctor_name': self.doctor_name,
            'specialty': self.specialty,
            'datetime': self.appointment_time.strftime('%d %b %Y • %I:%M %p') if self.appointment_time else '',
            'status': self.status,
            'notes': self.notes
        }
