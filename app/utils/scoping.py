"""
Phase 1.2 — Query-Level Data Scoping
Even if a decorator is bypassed, these functions enforce DB-level ownership checks.
A caregiver can only read vitals for their linked patient. A doctor can only query their patients.
Integration: called at the top of any route or API that reads patient data.
"""
from flask import session, abort
from app.models.user import User


def get_scoped_patient_id(requested_patient_id: int = None) -> int:
    """
    Returns the patient_id the current user is allowed to access.

    Rules:
      - patient: can only access their own data (session user_id)
      - caregiver: can only access their linked patient (User.caretaker_id == session user_id)
      - doctor: can only access patients where User.primary_doctor_id == session user_id
      - If requested_patient_id is given, it must pass the ownership check or 403 is raised
    """
    user_id = session.get('user_id')
    role = session.get('user_role')

    if not user_id:
        abort(401)

    if role == 'patient':
        # Patients can only see their own records
        if requested_patient_id and requested_patient_id != user_id:
            abort(403)
        return user_id

    elif role == 'caregiver':
        # Find the patient this caregiver is linked to
        patient = User.query.filter_by(
            caretaker_id=user_id, role='patient'
        ).first()
        if not patient:
            abort(403)
        if requested_patient_id and requested_patient_id != patient.id:
            abort(403)
        return patient.id

    elif role in ('doctor', 'clinician'):
        if requested_patient_id:
            # Verify this patient belongs to this doctor
            patient = User.query.filter_by(
                id=requested_patient_id,
                primary_doctor_id=user_id,
                role='patient'
            ).first()
            if not patient:
                abort(403)
            return requested_patient_id
        # If no specific patient requested, return None (doctor sees all their patients)
        return None

    abort(403)


def get_doctor_patients():
    """
    Returns queryset of all patients assigned to the logged-in doctor.
    """
    user_id = session.get('user_id')
    role = session.get('user_role')
    if role not in ('doctor', 'clinician'):
        abort(403)
    return User.query.filter_by(primary_doctor_id=user_id, role='patient').all()


def assert_patient_access(patient_id: int):
    """
    Raises 403 if the current session user has no claim over patient_id.
    Use this as a guard inside any function that touches patient data.
    """
    get_scoped_patient_id(requested_patient_id=patient_id)
