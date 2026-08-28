"""
Audit logging helper — called from routes to record patient data access.
Kept separate from decorators.py to avoid circular imports.
"""
from flask import session, request
from app.extensions import db
from app.models.audit_log import AuditLog


def log_audit(action: str, target_patient_id: int = None, status_code: int = 200):
    """
    Creates an AuditLog row. Call this inside any route that reads or writes patient data.

    Example:
        from app.utils.audit import log_audit
        log_audit('VIEW_VITALS', target_patient_id=patient_id)
    """
    try:
        entry = AuditLog(
            actor_user_id=session.get('user_id', 0),
            actor_role=session.get('user_role', 'unknown'),
            target_patient_id=target_patient_id,
            action=action,
            endpoint=request.path,
            ip_address=request.remote_addr,
            status_code=status_code
        )
        db.session.add(entry)
        db.session.commit()
    except Exception as e:
        # Audit logging must never crash the main request
        print(f'[AuditLog Warning] Failed to write audit log: {e}')
