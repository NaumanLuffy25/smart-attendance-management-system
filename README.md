# Smart Attendance Management System

A production-oriented Flask application for attendance management with user registration, camera-based face matching, liveness challenges, role-based login, dashboards, reports, search, analytics, and an admin panel.

## Features

- Role-based login for admins, teachers, and students/employees.
- User registration with name, ID, department/class, role, email, password, and photo upload.
- Camera-based attendance marking using stored face signatures.
- Randomized liveness challenge and multi-frame checks to reduce photo/video spoofing.
- Dashboard cards for total users, present, absent, and attendance percentage.
- Attendance history with timestamps, filters, and search by name, ID, date, or department.
- CSV and PDF report downloads.
- Low-attendance notifications.
- Canvas charts for attendance trends and department summaries.
- Admin panel for adding, editing, and deleting users.
- Responsive modern UI.

## Important Face Recognition Note

This project includes a pluggable browser-camera face signature matcher so the system runs without native ML dependencies. For high-security production deployments, replace `app/services/recognition.py` with a model-backed implementation such as InsightFace, FaceNet, ArcFace, or a cloud biometric provider, and add a certified presentation-attack-detection model.

The current liveness layer uses randomized motion challenges plus frame-variance checks. It is useful as a baseline deterrent, not a substitute for certified anti-spoofing.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python run.py
```

Open `http://127.0.0.1:5000`.

Default admin credentials are loaded from `.env.example` unless overridden:

- Email: `admin@example.com`
- Password: `ChangeMe123!`

## Deployment

1. Set strong environment variables: `SECRET_KEY`, `ADMIN_EMAIL`, `ADMIN_PASSWORD`, and `DATABASE_URL`.
2. Use PostgreSQL or MySQL for multi-user production deployments.
3. Serve with a WSGI server such as Waitress on Windows or Gunicorn on Linux.
4. Put the app behind HTTPS so camera access and login cookies are secure.
5. Configure backups for the database and `instance/uploads`.
6. Replace the baseline recognition service with a model-backed biometric service for real production identity assurance.

Example production command with Waitress:

```powershell
pip install waitress
waitress-serve --host=0.0.0.0 --port=8000 "app:create_app()"
```

## Project Structure

```text
app/
  __init__.py          App factory and seed logic
  models.py            Database models
  forms.py             Form helpers and validation constants
  routes/              Auth, admin, attendance, dashboard, reports
  services/            Recognition, reporting, notifications, analytics
  static/              CSS and JavaScript
  templates/           Jinja pages
run.py                 Local entrypoint
requirements.txt       Python dependencies
```
