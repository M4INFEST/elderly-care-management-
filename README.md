# CareCompanion Pro

CareCompanion Pro is a digital health and elderly-care support platform. It brings patient information, daily care tasks, health observations, alerts, and communication tools into one web application for patients, family caregivers, doctors, and clinicians.

## Why this project matters

Older adults may live alone, manage several medicines, or need support from people who are not in the same location. Caregivers and healthcare professionals can also miss important changes when information is spread across phone calls, paper notes, and separate applications.

CareCompanion Pro helps by:

- giving caregivers a clearer view of a patient's daily wellbeing;
- helping patients and families track medicines, appointments, vitals, reports, and alerts;
- supporting faster awareness of emergencies, falls, unusual vitals, and geofence events;
- improving coordination between patients, caregivers, doctors, and clinicians;
- keeping care information organized in one role-based system;
- making preventive care and regular monitoring easier to maintain.

This project is intended as a care-support and monitoring tool. It does not replace a qualified healthcare professional, emergency services, or an official medical diagnosis.

## Main features

### Patient care

- Patient dashboard and personal health information
- Vitals tracking, including heart rate, blood pressure, oxygen level, temperature, respiratory rate, blood sugar, steps, sleep, and water intake
- Medication schedule and status tracking
- Appointment information and lab report records
- Emergency request and alert visibility

### Caregiver support

- Caregiver dashboard for assigned patients
- Patient wellbeing and activity overview
- Medicine and appointment monitoring
- Alerts for missed medicines, vital warnings, emergencies, and other care events
- Geofence support for monitoring a patient's expected location

### Clinical workflows

- Separate doctor and clinician areas
- Access to relevant patient information based on user role
- Vital history and care records to support clinical conversations
- Lab report visibility and patient follow-up information

### Smart and connected care

- Chatbot service for care-related assistance
- Emergency detection and alert escalation support
- Fall-detection integration using computer-vision services and model files
- Real-time communication support with Flask-SocketIO
- AI-assisted risk prediction and medication interaction checking services

AI and sensor features are assistive only. Results should be reviewed by a responsible human and must not be treated as definitive medical advice.

## Technology

- Python and Flask
- Flask-SQLAlchemy for database access
- Flask-SocketIO for real-time communication
- Flask-JWT-Extended and Flask-Bcrypt for authentication support
- SQLite for local development, with PostgreSQL support through `DATABASE_URL`
- Pandas, NumPy, scikit-learn, Joblib, OpenCV, and Ultralytics for data and AI-related features
- HTML, CSS, and JavaScript for the web interface

## Project structure

```text
carecompanion-pro/
|-- app/
|   |-- blueprints/       Web pages and API routes
|   |-- models/           Database models
|   |-- services/         Alerts, chatbot, AI, geofencing, and fall detection
|   |-- static/           CSS, JavaScript, images, and fonts
|   `-- templates/        Web page templates
|-- ai models/            Model files and supporting AI scripts
|-- instance/             Local application data and SQLite database
|-- uploads/              Uploaded reports and files
|-- requirements.txt      Python dependencies
|-- run.py                Application entry point
|-- start.py              Cross-platform startup script
|-- start.sh              Linux/macOS startup wrapper
`-- seed.py               Optional demo database setup
```

## Quick start

### Requirements

- Python 3.10 or newer
- Internet access during the first setup, so Python packages can be installed
- Git, if cloning the project from GitHub

### Recommended startup

From the project folder, the folder containing `run.py`, run:

```text
python start.py
```

The startup script automatically:

1. creates a local `.venv` virtual environment if one does not exist;
2. installs the packages listed in `requirements.txt`;
3. starts the application with `run.py`.

The script works on Windows, macOS, and Linux. Open the application at:

<http://localhost:5000>

Keep the terminal open while the app is running. Press `Ctrl+C` to stop it.

### Linux or macOS alternative

```bash
chmod +x start.sh
./start.sh
```

### Manual startup

After installing dependencies, start the server directly:

```text
python run.py
```

On Windows, manual virtual-environment activation is:

```powershell
.\.venv\Scripts\Activate.ps1
python run.py
```

If PowerShell blocks activation, use this temporary process-only setting:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

## Demo data

The application creates database tables automatically. For local development it uses SQLite by default. To load demo users and sample records, run this from a second terminal in the project folder:

```text
python seed.py
```

Warning: `seed.py` deletes and recreates all database tables before loading demo data. Do not run it against a database containing real data.

Demo password for all seeded accounts: `password123`

| Role | Email |
| --- | --- |
| Doctor | `priya.doctor@demo.com` |
| Caregiver | `priya.caregiver@demo.com` |
| Patient | `ramesh@demo.com` |

## Configuration

Create a `.env` file in the project root when custom settings are needed. Local development can run without database configuration because the app falls back to SQLite.

Important settings include:

```text
SECRET_KEY=replace-with-a-long-random-value
JWT_SECRET_KEY=replace-with-a-different-long-random-value
DATABASE_URL=postgresql://username:password@host:5432/database
FLASK_ENV=production
```

Use strong, private values for production secrets. Never commit `.env` or passwords to GitHub. The included `.gitignore` excludes local secrets, databases, virtual environments, uploads, and Python caches.

## Responsible use and security

- Do not use demo credentials in a production deployment.
- Do not upload real patient data to a public repository or unprotected server.
- Configure HTTPS and production-grade secret values before deployment.
- Review AI, fall-detection, and emergency alerts with a human before taking action.
- For a real emergency, contact local emergency services immediately.

## License

No license has been specified for this project yet. Add a license before distributing or accepting external contributions.
