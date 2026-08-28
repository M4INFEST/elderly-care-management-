from app.extensions import db
from datetime import datetime


class Medicine(db.Model):
    __tablename__ = 'medicines'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    dosage = db.Column(db.String(50), nullable=False)
    time = db.Column(db.String(20), nullable=False)  # e.g. "08:00 AM"
    note = db.Column(db.String(150), nullable=True)  # e.g. "After breakfast"
    status = db.Column(db.String(20), default='Upcoming')  # 'Taken', 'Missed', 'Upcoming'
    taken_at = db.Column(db.DateTime, nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'dosage': self.dosage,
            'time': self.time,
            'note': self.note,
            'status': self.status,
            'taken_at': self.taken_at.isoformat() if self.taken_at else None
        }