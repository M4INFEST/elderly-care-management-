from app import create_app
from app.extensions import db, bcrypt
from app.models import User, Vitals, Medicine, Alert, Appointment, Geofence, LabReport
from datetime import datetime, timedelta

app = create_app()

with app.app_context():
    # Re-create database tables with latest schema
    db.drop_all()
    db.create_all()

    # Seed Demo Users
    doctor = User(
        email='priya.doctor@demo.com',
        password_hash=bcrypt.generate_password_hash('password123').decode('utf-8'),
        role='doctor',
        name='Dr. Priya Sharma',
        phone='+91 98765 00001'
    )
    db.session.add(doctor)

    caregiver = User(
        email='priya.caregiver@demo.com',
        password_hash=bcrypt.generate_password_hash('password123').decode('utf-8'),
        role='caregiver',
        name='Priya Sharma',
        phone='+91 98765 00002'
    )
    db.session.add(caregiver)
    db.session.commit()

    patient = User(
        email='ramesh@demo.com',
        password_hash=bcrypt.generate_password_hash('password123').decode('utf-8'),
        role='patient',
        name='Ramesh Kumar',
        age=68,
        gender='Male',
        phone='+91 96765 43210',
        blood_group='O+',
        chronic_conditions='Hypertension, Type 2 Diabetes',
        caretaker_id=caregiver.id,
        primary_doctor_id=doctor.id
    )
    db.session.add(patient)
    db.session.commit()

    patient_id = patient.id

    # Seed Vitals History (7 Days)
    for i in range(7):
        v_date = datetime.utcnow() - timedelta(days=i)
        v = Vitals(
            patient_id=patient_id,
            heart_rate=72 + (i % 3),
            bp_systolic=120 + (i % 4),
            bp_diastolic=80 + (i % 2),
            oxygen_level=98 - (i % 2),
            temperature=36.6,
            respiratory_rate=18,
            blood_sugar=110 + (i * 2),
            steps=4532 - (i * 100),
            sleep_minutes=435,
            water_glasses=6,
            timestamp=v_date
        )
        db.session.add(v)

    # Seed Medicines
    meds = [
        Medicine(user_id=patient_id, name='Metformin 500mg', dosage='1 Tablet', time='08:00 AM', note='After breakfast', status='Taken'),
        Medicine(user_id=patient_id, name='Vitamin D3 1000 IU', dosage='1 Capsule', time='12:00 PM', note='After lunch', status='Upcoming'),
        Medicine(user_id=patient_id, name='Atorvastatin 10mg', dosage='1 Tablet', time='08:00 PM', note='After dinner', status='Upcoming')
    ]
    db.session.add_all(meds)

    # Seed Alerts
    alerts = [
        Alert(user_id=patient_id, title='Medicine Missed', alert_type='medicine_missed', detail='Afternoon dose of Vitamin D3 missed', priority='warning'),
        Alert(user_id=patient_id, title='Low Water Intake', alert_type='vital_warning', detail='Only 6 of 8 glasses logged', priority='info'),
        Alert(user_id=patient_id, title='Good Sleep Recorded', alert_type='vital_success', detail='7h 15m of quality sleep recorded', priority='success')
    ]
    db.session.add_all(alerts)

    # Seed Appointments
    appts = [
        Appointment(patient_id=patient_id, doctor_name='Dr. Priya Sharma', specialty='Cardiologist', appointment_time=datetime.utcnow() + timedelta(days=4), status='Upcoming'),
        Appointment(patient_id=patient_id, doctor_name='Dr. Suresh Babu', specialty='General Physician', appointment_time=datetime.utcnow() + timedelta(days=12), status='Upcoming')
    ]
    db.session.add_all(appts)

    # Seed Geofence
    fence = Geofence(
        patient_id=patient_id,
        zone_name='Home Boundary',
        center_lat=13.0827,
        center_lng=80.2707,
        radius_meters=500.0,
        address='Anna Nagar, Chennai, Tamil Nadu',
        is_inside=True
    )
    db.session.add(fence)

    # Seed Lab Reports
    labs = [
        LabReport(patient_id=patient_id, report_name='Complete Blood Count', report_type='Blood Test', status='Normal', file_size='2.4 MB'),
        LabReport(patient_id=patient_id, report_name='Lipid Profile', report_type='Blood Test', status='High', file_size='1.8 MB'),
        LabReport(patient_id=patient_id, report_name='HbA1c', report_type='Blood Test', status='Normal', file_size='1.1 MB')
    ]
    db.session.add_all(labs)

    db.session.commit()
    print("[SUCCESS] Complete CareCompanion Pro database successfully created & seeded!")