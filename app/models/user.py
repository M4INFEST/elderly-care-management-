from app.extensions import db
from datetime import datetime


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), nullable=False)  # 'patient', 'caregiver', 'doctor', 'clinician'
    name = db.Column(db.String(120), nullable=False)
    age = db.Column(db.Integer, nullable=True, default=68)
    gender = db.Column(db.String(20), nullable=True, default='Male')
    phone = db.Column(db.String(30), nullable=True, default='+91 98765 43210')
    blood_group = db.Column(db.String(10), nullable=True, default='O+')
    chronic_conditions = db.Column(db.String(255), nullable=True, default='Hypertension, Type 2 Diabetes')
    primary_doctor_id = db.Column(db.Integer, nullable=True)
    caretaker_id = db.Column(db.Integer, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'name': self.name,
            'role': self.role,
            'age': self.age,
            'gender': self.gender,
            'phone': self.phone,
            'blood_group': self.blood_group,
            'chronic_conditions': self.chronic_conditions
        }

    def __repr__(self):
        return f'<User {self.email} ({self.role})>'
