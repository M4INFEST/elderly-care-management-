"""
Phase 5.1 — Input Validation
Lightweight validators for every API endpoint that accepts user data.
Uses no external library — pure Python with explicit error messages.
"""
from flask import jsonify


class ValidationError(Exception):
    def __init__(self, message, field=None):
        self.message = message
        self.field = field
        super().__init__(message)


def validate_vitals(data: dict) -> dict:
    """
    Validates and coerces a vitals payload.
    Returns cleaned data dict or raises ValidationError.
    """
    errors = []

    hr = data.get('heart_rate')
    if hr is not None:
        try:
            hr = int(hr)
            if not (20 <= hr <= 300):
                errors.append('heart_rate must be between 20 and 300 bpm')
        except (TypeError, ValueError):
            errors.append('heart_rate must be a number')

    spo2 = data.get('oxygen_level') or data.get('spo2')
    if spo2 is not None:
        try:
            spo2 = int(spo2)
            if not (50 <= spo2 <= 100):
                errors.append('oxygen_level must be between 50 and 100')
        except (TypeError, ValueError):
            errors.append('oxygen_level must be a number')

    temp = data.get('temperature') or data.get('body_temperature')
    if temp is not None:
        try:
            temp = float(temp)
            if not (30.0 <= temp <= 45.0):
                errors.append('temperature must be between 30.0 and 45.0 °C')
        except (TypeError, ValueError):
            errors.append('temperature must be a number')

    sbp = data.get('bp_systolic') or data.get('blood_pressure_systolic')
    if sbp is not None:
        try:
            sbp = int(sbp)
            if not (50 <= sbp <= 300):
                errors.append('blood_pressure_systolic must be between 50 and 300')
        except (TypeError, ValueError):
            errors.append('blood_pressure_systolic must be a number')

    rr = data.get('respiratory_rate') or data.get('respiration_rate')
    if rr is not None:
        try:
            rr = int(rr)
            if not (4 <= rr <= 70):
                errors.append('respiratory_rate must be between 4 and 70')
        except (TypeError, ValueError):
            errors.append('respiratory_rate must be a number')

    if errors:
        raise ValidationError('; '.join(errors))

    return data


def validate_medicine_toggle(data: dict) -> dict:
    allowed_statuses = {'Taken', 'Missed', 'Upcoming'}
    status = data.get('status')
    if status not in allowed_statuses:
        raise ValidationError(
            f"status must be one of: {', '.join(allowed_statuses)}",
            field='status'
        )
    return data


def validate_email(email: str) -> str:
    if not email or '@' not in email or '.' not in email.split('@')[-1]:
        raise ValidationError('Invalid email address', field='email')
    return email.strip().lower()


def validation_error_response(e: ValidationError):
    """Standard JSON error response for validation failures."""
    return jsonify({
        'error': 'Validation failed',
        'detail': e.message,
        'field': e.field
    }), 422
