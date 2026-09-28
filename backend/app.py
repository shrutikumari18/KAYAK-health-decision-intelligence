import os
import pickle
import sqlite3
from datetime import datetime

import numpy as np
from flask import Flask, jsonify, redirect, render_template, request, session, url_for
from sklearn.ensemble import RandomForestClassifier

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "hospital.db")
MODEL_PATH = os.path.join(BASE_DIR, "models", "risk_model.pkl")

app = Flask(__name__)
app.config["SECRET_KEY"] = "hospital-management-secret-key"

PUBLIC_ROUTES = {"login", "signup", "api_login", "api_signup", "static"}


def get_db_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_db_connection()
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'Reception'
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            specialty TEXT NOT NULL,
            department TEXT NOT NULL,
            phone TEXT,
            status TEXT DEFAULT 'Available'
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT NOT NULL,
            phone TEXT,
            disease TEXT,
            room TEXT,
            admitted_on TEXT NOT NULL
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            doctor_id INTEGER NOT NULL,
            appointment_date TEXT NOT NULL,
            appointment_time TEXT NOT NULL,
            reason TEXT,
            status TEXT DEFAULT 'Scheduled',
            FOREIGN KEY (patient_id) REFERENCES patients(id),
            FOREIGN KEY (doctor_id) REFERENCES doctors(id)
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS bills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            description TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            bill_date TEXT NOT NULL,
            FOREIGN KEY (patient_id) REFERENCES patients(id)
        )
        """
    )

    user_count = connection.execute("SELECT COUNT(*) as count FROM users").fetchone()["count"]
    if user_count == 0:
        connection.execute(
            "INSERT INTO users (username, email, password, role) VALUES (?, ?, ?, ?)",
            ("admin", "admin@hospital.com", "admin123", "Admin"),
        )

    doctor_count = connection.execute("SELECT COUNT(*) as count FROM doctors").fetchone()["count"]
    if doctor_count == 0:
        connection.executemany(
            "INSERT INTO doctors (name, specialty, department, phone, status) VALUES (?, ?, ?, ?, ?)",
            [
                ("Dr. Aisha Khan", "Cardiology", "Cardiac Unit", "+92 300 1112233", "Available"),
                ("Dr. Bilal Ahmed", "Neurology", "Neuro Unit", "+92 300 1112244", "Available"),
                ("Dr. Sana Malik", "Orthopedics", "Surgery", "+92 300 1112255", "On Duty"),
            ],
        )

    patient_count = connection.execute("SELECT COUNT(*) as count FROM patients").fetchone()["count"]
    if patient_count == 0:
        connection.executemany(
            "INSERT INTO patients (name, age, gender, phone, disease, room, admitted_on) VALUES (?, ?, ?, ?, ?, ?, ?)",
            [
                ("Ali Hassan", 42, "Male", "+92 301 1001100", "Chest Pain", "ICU-1", "2026-09-08"),
                ("Sara Iqbal", 29, "Female", "+92 302 1201200", "Migraine", "Ward-B2", "2026-09-09"),
                ("Hamza Tariq", 58, "Male", "+92 303 1301300", "Fracture", "Ward-A1", "2026-09-07"),
                ("Nadia Noor", 35, "Female", "+92 304 1401400", "Pregnancy Care", "Ward-C3", "2026-09-10"),
            ],
        )

    appointment_count = connection.execute("SELECT COUNT(*) as count FROM appointments").fetchone()["count"]
    if appointment_count == 0:
        connection.executemany(
            "INSERT INTO appointments (patient_id, doctor_id, appointment_date, appointment_time, reason, status) VALUES (?, ?, ?, ?, ?, ?)",
            [
                (1, 1, "2026-09-12", "09:30", "Cardiac review", "Scheduled"),
                (2, 2, "2026-09-12", "11:00", "Neurology consultation", "Scheduled"),
                (3, 3, "2026-09-13", "15:30", "Bone treatment follow-up", "Confirmed"),
            ],
        )

    bill_count = connection.execute("SELECT COUNT(*) as count FROM bills").fetchone()["count"]
    if bill_count == 0:
        connection.executemany(
            "INSERT INTO bills (patient_id, amount, description, status, bill_date) VALUES (?, ?, ?, ?, ?)",
            [
                (1, 25000.00, "Cardiology consultation and ECG", "Paid", "2026-09-08"),
                (2, 12000.00, "Neurology consultation", "Pending", "2026-09-09"),
                (3, 45000.00, "Orthopedic surgery and room charges", "Paid", "2026-09-07"),
            ],
        )

    connection.commit()
    connection.close()


def generate_synthetic_risk_data(samples=1800):
    rng = np.random.default_rng(42)
    features = []
    labels = []

    for _ in range(samples):
        age = int(rng.integers(18, 90))
        blood_pressure = int(rng.integers(80, 190))
        heart_rate = int(rng.integers(50, 140))
        oxygen_level = int(rng.integers(76, 100))
        glucose = int(rng.integers(70, 240))
        temperature = round(float(rng.uniform(96.0, 104.0)), 1)
        bmi = round(float(rng.uniform(18.0, 38.0)), 1)
        severity = int(rng.integers(1, 11))

        risk_score = 0
        if age > 60:
            risk_score += 20
        if blood_pressure > 140:
            risk_score += 25
        if heart_rate > 100:
            risk_score += 15
        if oxygen_level < 90:
            risk_score += 30
        if glucose > 180:
            risk_score += 10
        if temperature > 100.4:
            risk_score += 15
        if bmi > 30:
            risk_score += 10
        risk_score += severity * 4

        if risk_score >= 90:
            label = "High Risk"
        elif risk_score >= 55:
            label = "Moderate Risk"
        else:
            label = "Low Risk"

        features.append([
            age,
            blood_pressure,
            heart_rate,
            oxygen_level,
            glucose,
            temperature,
            bmi,
            severity,
        ])
        labels.append(label)

    return np.array(features, dtype=float), np.array(labels)


def train_risk_model():
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    if os.path.exists(MODEL_PATH):
        with open(MODEL_PATH, "rb") as file:
            return pickle.load(file)

    X, y = generate_synthetic_risk_data()
    model = RandomForestClassifier(n_estimators=180, random_state=42)
    model.fit(X, y)

    with open(MODEL_PATH, "wb") as file:
        pickle.dump(model, file)

    return model


MODEL = train_risk_model()
init_db()


@app.before_request
def require_login():
    if request.endpoint in PUBLIC_ROUTES or request.endpoint is None:
        return None
    if "user" not in session:
        if request.path.startswith("/api/"):
            return jsonify({"error": "Authentication required"}), 401
        return redirect(url_for("login"))
    return None


def get_logged_user():
    if "user" in session:
        return session["user"]
    return None


def predict_risk(features):
    prediction = MODEL.predict(np.array([features], dtype=float))[0]
    probabilities = MODEL.predict_proba(np.array([features], dtype=float))[0]
    labels = MODEL.classes_
    confidence = float(np.max(probabilities))
    return prediction, confidence, labels.tolist(), probabilities.tolist()


def get_dashboard_stats():
    connection = get_db_connection()
    stats = {
        "patients": connection.execute("SELECT COUNT(*) as count FROM patients").fetchone()["count"],
        "doctors": connection.execute("SELECT COUNT(*) as count FROM doctors").fetchone()["count"],
        "appointments": connection.execute("SELECT COUNT(*) as count FROM appointments").fetchone()["count"],
        "revenue": connection.execute("SELECT COALESCE(SUM(amount), 0) as total FROM bills").fetchone()["total"],
    }
    connection.close()
    return stats


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()
        connection = get_db_connection()
        user = connection.execute(
            "SELECT * FROM users WHERE username = ? AND password = ?",
            (username, password),
        ).fetchone()
        connection.close()

        if user:
            session["user"] = {
                "id": user["id"],
                "username": user["username"],
                "email": user["email"],
                "role": user["role"],
            }
            return redirect(url_for("index"))

        return render_template("login.html", error="Invalid username or password.")

    return render_template("login.html")


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"].strip()
        email = request.form["email"].strip()
        password = request.form["password"].strip()
        role = request.form.get("role", "Reception")

        if not username or not email or not password:
            return render_template("signup.html", error="Please fill all required fields.")

        connection = get_db_connection()
        existing = connection.execute(
            "SELECT id FROM users WHERE username = ? OR email = ?",
            (username, email),
        ).fetchone()
        if existing:
            connection.close()
            return render_template("signup.html", error="Username or email already exists.")

        connection.execute(
            "INSERT INTO users (username, email, password, role) VALUES (?, ?, ?, ?)",
            (username, email, password, role),
        )
        connection.commit()
        connection.close()
        return redirect(url_for("login"))

    return render_template("signup.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
def index():
    stats = get_dashboard_stats()
    connection = get_db_connection()
    recent_patients = connection.execute(
        "SELECT * FROM patients ORDER BY id DESC LIMIT 4"
    ).fetchall()
    recent_appointments = connection.execute(
        "SELECT a.id, p.name as patient_name, d.name as doctor_name, a.appointment_date, a.appointment_time, a.status "
        "FROM appointments a "
        "JOIN patients p ON p.id = a.patient_id "
        "JOIN doctors d ON d.id = a.doctor_id "
        "ORDER BY a.id DESC LIMIT 5"
    ).fetchall()
    connection.close()
    user = get_logged_user()
    return render_template("dashboard.html", stats=stats, recent_patients=recent_patients, recent_appointments=recent_appointments, user=user)


@app.route("/patients", methods=["GET", "POST"])
def patients():
    if request.method == "POST":
        connection = get_db_connection()
        connection.execute(
            "INSERT INTO patients (name, age, gender, phone, disease, room, admitted_on) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                request.form["name"],
                request.form["age"],
                request.form["gender"],
                request.form["phone"],
                request.form["disease"],
                request.form["room"],
                request.form["admitted_on"] or datetime.today().strftime("%Y-%m-%d"),
            ),
        )
        connection.commit()
        connection.close()
        return redirect(url_for("patients"))

    connection = get_db_connection()
    patient_list = connection.execute("SELECT * FROM patients ORDER BY id DESC").fetchall()
    connection.close()
    return render_template("patients.html", patients=patient_list)


@app.route("/doctors", methods=["GET", "POST"])
def doctors():
    if request.method == "POST":
        connection = get_db_connection()
        connection.execute(
            "INSERT INTO doctors (name, specialty, department, phone, status) VALUES (?, ?, ?, ?, ?)",
            (
                request.form["name"],
                request.form["specialty"],
                request.form["department"],
                request.form["phone"],
                request.form["status"],
            ),
        )
        connection.commit()
        connection.close()
        return redirect(url_for("doctors"))

    connection = get_db_connection()
    doctor_list = connection.execute("SELECT * FROM doctors ORDER BY id DESC").fetchall()
    connection.close()
    return render_template("doctors.html", doctors=doctor_list)


@app.route("/appointments", methods=["GET", "POST"])
def appointments():
    if request.method == "POST":
        connection = get_db_connection()
        connection.execute(
            "INSERT INTO appointments (patient_id, doctor_id, appointment_date, appointment_time, reason, status) VALUES (?, ?, ?, ?, ?, ?)",
            (
                request.form["patient_id"],
                request.form["doctor_id"],
                request.form["appointment_date"],
                request.form["appointment_time"],
                request.form["reason"],
                request.form["status"],
            ),
        )
        connection.commit()
        connection.close()
        return redirect(url_for("appointments"))

    connection = get_db_connection()
    appointment_list = connection.execute(
        "SELECT a.id, p.name as patient_name, d.name as doctor_name, a.appointment_date, a.appointment_time, a.reason, a.status "
        "FROM appointments a "
        "JOIN patients p ON p.id = a.patient_id "
        "JOIN doctors d ON d.id = a.doctor_id "
        "ORDER BY a.id DESC"
    ).fetchall()
    patients = connection.execute("SELECT id, name FROM patients ORDER BY name").fetchall()
    doctors = connection.execute("SELECT id, name FROM doctors ORDER BY name").fetchall()
    connection.close()
    return render_template("appointments.html", appointments=appointment_list, patients=patients, doctors=doctors)


@app.route("/billing", methods=["GET", "POST"])
def billing():
    if request.method == "POST":
        connection = get_db_connection()
        connection.execute(
            "INSERT INTO bills (patient_id, amount, description, status, bill_date) VALUES (?, ?, ?, ?, ?)",
            (
                request.form["patient_id"],
                request.form["amount"],
                request.form["description"],
                request.form["status"],
                request.form["bill_date"] or datetime.today().strftime("%Y-%m-%d"),
            ),
        )
        connection.commit()
        connection.close()
        return redirect(url_for("billing"))

    connection = get_db_connection()
    bill_list = connection.execute(
        "SELECT b.id, p.name as patient_name, b.amount, b.description, b.status, b.bill_date "
        "FROM bills b "
        "JOIN patients p ON p.id = b.patient_id "
        "ORDER BY b.id DESC"
    ).fetchall()
    patients = connection.execute("SELECT id, name FROM patients ORDER BY name").fetchall()
    connection.close()
    return render_template("billing.html", bills=bill_list, patients=patients)


@app.route("/ml", methods=["GET", "POST"])
def ml_dashboard():
    prediction = None
    if request.method == "POST":
        features = [
            float(request.form["age"]),
            float(request.form["blood_pressure"]),
            float(request.form["heart_rate"]),
            float(request.form["oxygen_level"]),
            float(request.form["glucose"]),
            float(request.form["temperature"]),
            float(request.form["bmi"]),
            float(request.form["severity"]),
        ]
        prediction_label, confidence, labels, probabilities = predict_risk(features)
        prediction = {
            "label": prediction_label,
            "confidence": round(confidence * 100, 2),
            "labels": labels,
            "probabilities": [round(float(value) * 100, 2) for value in probabilities],
        }
    return render_template("ml.html", prediction=prediction)


# JSON API used by the React frontend. The server-rendered pages above remain
# available, so either UI can be used against the same SQLite data.
def api_payload():
    return request.get_json(silent=True) or request.form.to_dict()


def rows_to_dicts(rows):
    return [dict(row) for row in rows]


@app.route("/api/login", methods=["POST"])
def api_login():
    data = api_payload()
    username = data.get("username", "").strip()
    password = data.get("password", "").strip()
    connection = get_db_connection()
    user = connection.execute(
        "SELECT * FROM users WHERE username = ? AND password = ?", (username, password)
    ).fetchone()
    connection.close()
    if not user:
        return jsonify({"error": "Invalid username or password."}), 401
    session["user"] = {
        "id": user["id"], "username": user["username"], "email": user["email"], "role": user["role"]
    }
    return jsonify({"user": session["user"]})


@app.route("/api/logout", methods=["POST"])
def api_logout():
    session.clear()
    return jsonify({"ok": True})


@app.route("/api/me")
def api_me():
    return jsonify({"user": get_logged_user()})


@app.route("/api/dashboard")
def api_dashboard():
    connection = get_db_connection()
    recent_patients = connection.execute("SELECT * FROM patients ORDER BY id DESC LIMIT 4").fetchall()
    recent_appointments = connection.execute(
        "SELECT a.id, p.name as patient_name, d.name as doctor_name, a.appointment_date, "
        "a.appointment_time, a.status FROM appointments a JOIN patients p ON p.id = a.patient_id "
        "JOIN doctors d ON d.id = a.doctor_id ORDER BY a.id DESC LIMIT 5"
    ).fetchall()
    connection.close()
    return jsonify({"stats": get_dashboard_stats(), "recent_patients": rows_to_dicts(recent_patients),
                    "recent_appointments": rows_to_dicts(recent_appointments)})


@app.route("/api/patients", methods=["GET", "POST"])
def api_patients():
    connection = get_db_connection()
    if request.method == "POST":
        data = api_payload()
        required = ("name", "age", "gender")
        if any(not str(data.get(field, "")).strip() for field in required):
            connection.close()
            return jsonify({"error": "Name, age and gender are required."}), 400
        cursor = connection.execute(
            "INSERT INTO patients (name, age, gender, phone, disease, room, admitted_on) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (data["name"].strip(), data["age"], data["gender"], data.get("phone", ""), data.get("disease", ""),
             data.get("room", ""), data.get("admitted_on") or datetime.today().strftime("%Y-%m-%d")),
        )
        connection.commit()
        patient = connection.execute("SELECT * FROM patients WHERE id = ?", (cursor.lastrowid,)).fetchone()
        connection.close()
        return jsonify(dict(patient)), 201
    patients = connection.execute("SELECT * FROM patients ORDER BY id DESC").fetchall()
    connection.close()
    return jsonify({"patients": rows_to_dicts(patients)})


@app.route("/api/doctors", methods=["GET", "POST"])
def api_doctors():
    connection = get_db_connection()
    if request.method == "POST":
        data = api_payload()
        required = ("name", "specialty", "department")
        if any(not str(data.get(field, "")).strip() for field in required):
            connection.close()
            return jsonify({"error": "Name, specialty and department are required."}), 400
        cursor = connection.execute(
            "INSERT INTO doctors (name, specialty, department, phone, status) VALUES (?, ?, ?, ?, ?)",
            (data["name"].strip(), data["specialty"].strip(), data["department"].strip(), data.get("phone", ""),
             data.get("status", "Available")),
        )
        connection.commit()
        doctor = connection.execute("SELECT * FROM doctors WHERE id = ?", (cursor.lastrowid,)).fetchone()
        connection.close()
        return jsonify(dict(doctor)), 201
    doctors = connection.execute("SELECT * FROM doctors ORDER BY id DESC").fetchall()
    connection.close()
    return jsonify({"doctors": rows_to_dicts(doctors)})


@app.route("/api/appointments", methods=["GET", "POST"])
def api_appointments():
    connection = get_db_connection()
    if request.method == "POST":
        data = api_payload()
        required = ("patient_id", "doctor_id", "appointment_date", "appointment_time")
        if any(not str(data.get(field, "")).strip() for field in required):
            connection.close()
            return jsonify({"error": "Patient, doctor, date and time are required."}), 400
        connection.execute(
            "INSERT INTO appointments (patient_id, doctor_id, appointment_date, appointment_time, reason, status) VALUES (?, ?, ?, ?, ?, ?)",
            (data["patient_id"], data["doctor_id"], data["appointment_date"], data["appointment_time"],
             data.get("reason", ""), data.get("status", "Scheduled")),
        )
        connection.commit()
    appointments = connection.execute(
        "SELECT a.id, p.name as patient_name, d.name as doctor_name, a.appointment_date, a.appointment_time, a.reason, a.status "
        "FROM appointments a JOIN patients p ON p.id = a.patient_id JOIN doctors d ON d.id = a.doctor_id ORDER BY a.id DESC"
    ).fetchall()
    connection.close()
    return jsonify({"appointments": rows_to_dicts(appointments)}), 201 if request.method == "POST" else 200


@app.route("/api/bills", methods=["GET", "POST"])
def api_bills():
    connection = get_db_connection()
    if request.method == "POST":
        data = api_payload()
        required = ("patient_id", "amount", "description")
        if any(not str(data.get(field, "")).strip() for field in required):
            connection.close()
            return jsonify({"error": "Patient, amount and description are required."}), 400
        connection.execute(
            "INSERT INTO bills (patient_id, amount, description, status, bill_date) VALUES (?, ?, ?, ?, ?)",
            (data["patient_id"], data["amount"], data["description"], data.get("status", "Pending"),
             data.get("bill_date") or datetime.today().strftime("%Y-%m-%d")),
        )
        connection.commit()
    bills = connection.execute(
        "SELECT b.id, p.name as patient_name, b.amount, b.description, b.status, b.bill_date "
        "FROM bills b JOIN patients p ON p.id = b.patient_id ORDER BY b.id DESC"
    ).fetchall()
    connection.close()
    return jsonify({"bills": rows_to_dicts(bills)}), 201 if request.method == "POST" else 200


@app.route("/api/risk", methods=["POST"])
def api_risk():
    data = api_payload()
    fields = ("age", "blood_pressure", "heart_rate", "oxygen_level", "glucose", "temperature", "bmi", "severity")
    try:
        features = [float(data[field]) for field in fields]
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "Please enter all clinical values."}), 400
    label, confidence, labels, probabilities = predict_risk(features)
    return jsonify({"label": label, "confidence": round(confidence * 100, 2), "labels": labels,
                    "probabilities": [round(float(value) * 100, 2) for value in probabilities]})


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)
