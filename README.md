# SwasthyaSaathi 🩺

**Multilingual AI Rural Health Triage, ASHA Worker Registry, & Emergency Referral Platform**

SwasthyaSaathi is a production-ready full-stack healthcare web application built with **Django**, **scikit-learn**, **PostgreSQL / SQLite**, **WhiteNoise**, and **Docker**. It supports **English, Hindi (हिन्दी), Gujarati (ગુજરાતી), Marathi (मराठी), and Tamil (தமிழ்)** for rural patients, ASHA workers, and district health teams.

---

## Key Capabilities

- **Multilingual AI Symptom Triage (`/api/chat/`)**: Random Forest disease-prediction engine trained on symptom datasets (`Training.csv`, `Symptom_severity.csv`, `symptom_precaution.csv`, `symptom_Description.csv`) with emergency red-flag detection (e.g., chest pain, severe breathing difficulty), follow-up questions, and voice input support.
- **Nearby Healthcare Facility Lookup (`/api/facilities/`)**: Combines local facility data with live OpenStreetMap (Overpass API) lookups sorted by distance.
- **ASHA Worker Patient Registry (`/api/patients/`, `/api/patients/add/`)**: Role-restricted patient intake, triage priority tracking, and quick-triage handoff.
- **Medicine Reminders & Custom Medication Tracker (`/api/medicines/`, `/api/profile/medicines/`)**: Patient-scoped daily dose tracking.
- **Emergency SOS & Printable Referral Slips (`/api/emergency/sos/`, `/referral/<session_id>/`)**: Sends GPS-tagged emergency email alerts (when SMTP is configured) and generates printable referral slips.
- **Admin Analytics Dashboard (`/dashboard/`, `/dashboard/export/`)**: Staff-authenticated patient analytics with CSV export.
- **WhatsApp / Twilio Webhook (`/api/whatsapp/`)**: Multi-language SMS/WhatsApp triage integration.

---

## Security & Production Hardening

- **Zero Hardcoded Secrets**: `SECRET_KEY`, `DATABASE_URL`, `ALLOWED_HOSTS`, and SMTP credentials are loaded strictly via environment variables (`python-decouple` + `dj-database-url`).
- **Role-Based Access Control**: Patient records (`/api/patients/`), ASHA intake (`/api/patients/add/`), and `/dashboard/` require authenticated `asha`, `admin`, or `is_staff` accounts.
- **CSRF Protection**: Enforced across all web endpoints with automatic `X-CSRFToken` handling in `app.js`.
- **Static Asset Serving**: Configured with **WhiteNoise** (`CompressedStaticFilesStorage`) and **Gunicorn** for single-service cloud deployment.
- **Automated CI**: GitHub Actions workflow (`.github/workflows/ci.yml`) runs `manage.py check` and `manage.py test` on every push.

---

## Free Cloud Deployment (Render + PostgreSQL — $0/month)

This repository includes a `render.yaml` Blueprint for 1-click free deployment on [Render](https://render.com/):

1. Push this repository to a **GitHub** repo.
2. Log in to [Render](https://dashboard.render.com/) and click **New + → Blueprint**.
3. Connect your GitHub repository. Render automatically detects `render.yaml` and provisions:
   - A free **PostgreSQL** database (`swasthya-db`)
   - A free **Python Web Service** (`swasthya-saathi`) running `migrate`, `collectstatic`, `seed_db`, and `gunicorn`.
4. *(Optional)* In the Render service **Environment** tab, add `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD` (e.g., a Gmail App Password) if you want live Emergency SOS emails enabled.
5. Create a real admin account via Render Shell (or locally against the DB):
   ```bash
   python manage.py createsuperuser
   ```

---

## Local Development

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Copy and configure environment variables
cp ../.env.example ../.env

# Run migrations, seed demo data, and start server
python manage.py migrate
python manage.py seed_db
python manage.py runserver
```

- App UI: `http://127.0.0.1:8000/` (Landing) and `http://127.0.0.1:8000/app/` (Triage App)
- Demo ASHA account created by `seed_db`: `asha_demo` / `asha1234`
- Run tests:
  ```bash
  python manage.py test
  ```

---

## Docker Compose (Local Multi-Container)

```bash
docker compose up --build
```

- Nginx reverse proxy: `http://localhost:3000`
- Django backend: `http://localhost:8000`
