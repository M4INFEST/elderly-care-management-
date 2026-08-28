"""
Phase 1.4 — Audit Log Model
Records every access to patient data: who accessed what, when, and from where.
Integration: imported in app/models/__init__.py and logged via log_audit() in decorators.
"""
from app.extensions import db
from datetime import datetime


class AuditLog(db.Model):
    __tablename__ = 'audit_logs'

    id = db.Column(db.Integer, primary_key=True)

    # Who performed the action
    actor_user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    actor_role = db.Column(db.String(50), nullable=False)

    # What patient's data was accessed (nullable for non-patient-specific actions)
    target_patient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    # What happened
    action = db.Column(db.String(100), nullable=False)   # e.g. "VIEW_VITALS", "TOGGLE_MEDICINE"
    endpoint = db.Column(db.String(200), nullable=True)  # URL path accessed
    ip_address = db.Column(db.String(45), nullable=True) # IPv4 or IPv6

    # Outcome
    status_code = db.Column(db.Integer, nullable=True)   # HTTP status returned
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'actor_user_id': self.actor_user_id,
            'actor_role': self.actor_role,
            'target_patient_id': self.target_patient_id,
            'action': self.action,
            'endpoint': self.endpoint,
            'ip_address': self.ip_address,
            'status_code': self.status_code,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }

    def __repr__(self):
        return f'<AuditLog {self.actor_role}:{self.actor_user_id} → {self.action}>'
