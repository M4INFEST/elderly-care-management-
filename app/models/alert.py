from app.extensions import db
from datetime import datetime


class Alert(db.Model):
    __tablename__ = 'alerts'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    alert_type = db.Column(db.String(50), nullable=False)  # 'emergency', 'vital_spike', 'medicine_missed', 'geofence'
    detail = db.Column(db.String(255), nullable=True)
    priority = db.Column(db.String(20), default='warning')  # 'critical', 'warning', 'info', 'success'
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    resolved = db.Column(db.Boolean, default=False)

    # Phase 3.2 — Acknowledgement tracking for escalation logic
    acknowledged_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    acknowledged_at = db.Column(db.DateTime, nullable=True)
    escalated = db.Column(db.Boolean, default=False)  # True once escalation has fired

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'alert_type': self.alert_type,
            'detail': self.detail,
            'priority': self.priority,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'resolved': self.resolved,
            'acknowledged_by': self.acknowledged_by,
            'acknowledged_at': self.acknowledged_at.isoformat() if self.acknowledged_at else None,
            'escalated': self.escalated
        }