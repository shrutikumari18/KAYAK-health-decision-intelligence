# Hospital Management System

A complete hospital management system built with Python and Flask. It includes:

- Patient management
- Doctor management
- Appointment booking
- Billing records
- Dashboard analytics
- ML-based risk prediction for patient triage

## Features

- End-to-end hospital operations dashboard
- SQLite database for persistence
- Add and view records for doctors, patients, appointments, and bills
- Simple ML model trained on synthetic hospital data
- Basic risk prediction for patient severity

## Run locally

1. Install dependencies:
   python -m pip install -r requirements.txt

2. Start the app:
   python app.py

3. Open the browser:
   http://localhost:5000

## Project structure

- `app.py` - Flask app and routes
- `templates/` - HTML pages
- `static/styles.css` - UI styles
- `hospital.db` - local SQLite database generated at runtime
- `models/risk_model.pkl` - trained ML model generated at runtime
