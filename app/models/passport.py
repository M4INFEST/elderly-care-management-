from app.extensions import db


class HealthPassport(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, nullable=False)
    allergies = db.Column(db.Text)
    conditions = db.Column(db.Text)
    medications = db.Column(db.Text)
    last_updated = db.Column(db.DateTime, server_default=db.func.current_timestamp())
