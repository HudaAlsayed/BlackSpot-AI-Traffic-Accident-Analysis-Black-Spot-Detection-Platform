from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash, send_file, Response
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os
import json
import uuid
import math
import csv
import io
import urllib.request as _urllib_req
from datetime import datetime
from functools import wraps

# ─── Routing helpers ──────────────────────────────────────────────────────────

def haversine_m(lat1, lon1, lat2, lon2):
    R = 6_371_000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))

_RISK_ORDER = {"Safe": 0, "Low Risk": 1, "Medium Risk": 2, "High Risk": 3}

def blackspot_risk_level(severity, accident_count):
    if severity >= 2.5 or accident_count >= 500:
        return "High Risk"
    if severity >= 1.8 or accident_count >= 100:
        return "Medium Risk"
    return "Low Risk"

def sort_blackspots(spots):
    return sorted(
        spots,
        key=lambda spot: (
            -_RISK_ORDER.get(spot["risk_level"], 0),
            -float(spot.get("severity") or 0),
            -int(spot.get("accident_count") or 0)
        )
    )

def load_dbscan_blackspots():
    path = os.path.join(os.path.dirname(__file__), "data", "dbscan_results.csv")
    if not os.path.exists(path):
        return None
    import pandas as pd
    df = pd.read_csv(path)
    df = df[df["Cluster"] != -1].copy()
    if df.empty:
        return []
    grouped = df.groupby("Cluster").agg(
        latitude=("Start_Lat", "mean"),
        longitude=("Start_Lng", "mean"),
        severity=("Severity", "mean"),
        accident_count=("Cluster", "size")
    ).reset_index()
    spots = []
    for _, row in grouped.iterrows():
        severity = float(row["severity"])
        accident_count = int(row["accident_count"])
        spots.append({
            "id": int(row["Cluster"]),
            "cluster_id": int(row["Cluster"]),
            "latitude": float(row["latitude"]),
            "longitude": float(row["longitude"]),
            "risk_level": blackspot_risk_level(severity, accident_count),
            "severity": severity,
            "accident_count": accident_count,
            "assigned": 0,
        })
    return sort_blackspots(spots)

# ─── File upload helpers ───────────────────────────────────────────────────────

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "static", "uploads")
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "webp"}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def save_uploaded_photos(file_list):
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    paths = []
    for f in file_list:
        if f and f.filename and allowed_file(f.filename):
            ext = f.filename.rsplit(".", 1)[1].lower()
            fname = f"{uuid.uuid4().hex}.{ext}"
            f.save(os.path.join(UPLOAD_FOLDER, fname))
            paths.append(f"uploads/{fname}")
    return paths

app = Flask(__name__)
app.secret_key = "road_safety_secret_key_2024"

# ─── Database Setup ────────────────────────────────────────────────────────────

DB_PATH = "road_safety.db"

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def has_column(conn, table, column):
    return any(row["name"] == column for row in conn.execute(f"PRAGMA table_info({table})").fetchall())

def clean_text(value):
    return (value or "").strip()

def normalize_name(name):
    return " ".join(clean_text(name).split()).lower()

PASSWORD_RULES_TEXT = "Password must be at least 8 characters and include an uppercase letter, a lowercase letter, a number, and a special character."

def valid_password(password):
    return (
        len(password) >= 8
        and any(ch.isupper() for ch in password)
        and any(ch.islower() for ch in password)
        and any(ch.isdigit() for ch in password)
        and any(not ch.isalnum() for ch in password)
    )

def init_db():
    conn = get_db()
    c = conn.cursor()

    c.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        username TEXT UNIQUE,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT DEFAULT 'driver',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS authorities (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        full_name TEXT NOT NULL,
        military_number TEXT UNIQUE NOT NULL,
        national_id TEXT UNIQUE NOT NULL,
        department TEXT,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        status TEXT DEFAULT 'active',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS admins (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        username TEXT UNIQUE,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        reporter_name TEXT,
        location TEXT NOT NULL,
        description TEXT NOT NULL,
        latitude REAL,
        longitude REAL,
        risk_level TEXT,
        status TEXT DEFAULT 'Pending',
        authority_note TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS predictions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        input_data TEXT,
        prediction TEXT,
        explanations TEXT,
        recommendations TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS blackspots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cluster_id INTEGER,
        latitude REAL,
        longitude REAL,
        risk_level TEXT,
        severity REAL,
        accident_count INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Schema migrations for existing databases
    for col in ["accident_time", "weather", "road_condition", "junction_type", "traffic_control", "photo_paths"]:
        try:
            c.execute(f"ALTER TABLE reports ADD COLUMN {col} TEXT")
        except Exception:
            pass
    try:
        c.execute("ALTER TABLE blackspots ADD COLUMN assigned INTEGER DEFAULT 0")
    except Exception:
        pass

    for tbl, col in [("users", "username"), ("admins", "username")]:
        try:
            c.execute(f"ALTER TABLE {tbl} ADD COLUMN {col} TEXT")
        except Exception:
            pass
    for tbl, col in [("users", "username"), ("admins", "username")]:
        try:
            c.execute(f"CREATE UNIQUE INDEX IF NOT EXISTS idx_{tbl}_{col} ON {tbl}({col}) WHERE {col} IS NOT NULL")
        except Exception:
            pass

    # Seed default admin — migrate to @blackspotai.jo domain
    c.execute("UPDATE admins SET email='admin@blackspotai.jo' WHERE email='admin@roadsafety.jo'")
    existing = c.execute("SELECT id FROM admins WHERE email='admin@blackspotai.jo'").fetchone()
    if not existing:
        c.execute("INSERT INTO admins (name, username, email, password_hash) VALUES (?,?,?,?)",
                  ("System Admin", "Admin1", "admin@blackspotai.jo", generate_password_hash("Admin@1234")))
    else:
        c.execute("UPDATE admins SET username='Admin1' WHERE email='admin@blackspotai.jo' AND (username IS NULL OR username='')")

    # Migrate authority to 5-digit mil#, 10-digit NID, 4-word full name
    c.execute("""UPDATE authorities
                 SET military_number='12345', national_id='1234567890',
                     full_name='Captain Ahmad Ali Hassan'
                 WHERE military_number IN ('MIL001','12345','1234')""")
    existing = c.execute("SELECT id FROM authorities WHERE military_number='12345'").fetchone()
    if not existing:
        c.execute("""INSERT INTO authorities (full_name, military_number, national_id, department, email, password_hash)
                     VALUES (?,?,?,?,?,?)""",
                  ("Captain Ahmad Ali Hassan", "12345", "1234567890", "Traffic Police",
                   "authority@roadsafety.jo", generate_password_hash("Auth@1234")))

    # Seed sample blackspots (Jordan coordinates)
    existing = c.execute("SELECT id FROM blackspots LIMIT 1").fetchone()
    if not existing:
        spots = [
            (1, 31.9539, 35.9106, "High Risk", 3.2, 45),
            (2, 31.9700, 35.8800, "High Risk", 2.8, 38),
            (3, 32.0000, 35.8700, "Medium Risk", 2.1, 22),
            (4, 31.9200, 35.9300, "Medium Risk", 1.9, 18),
            (5, 31.9800, 35.9200, "Low Risk", 1.2, 9),
        ]
        c.executemany("INSERT INTO blackspots (cluster_id, latitude, longitude, risk_level, severity, accident_count) VALUES (?,?,?,?,?,?)", spots)

    conn.commit()
    conn.close()

# ─── Auth Decorators ──────────────────────────────────────────────────────────

def driver_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get("role") != "driver" or "user_id" not in session:
            print("PROTECTED ROUTE BLOCKED role_required=driver session_keys=", list(session.keys()))
            return redirect(url_for('driver_login'))
        return f(*args, **kwargs)
    return decorated

login_required = driver_required

def authority_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get("role") != "authority" or "authority_id" not in session:
            print("PROTECTED ROUTE BLOCKED role_required=authority session_keys=", list(session.keys()))
            return redirect(url_for('authority_login'))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get("role") != "admin" or "admin_id" not in session:
            print("PROTECTED ROUTE BLOCKED role_required=admin session_keys=", list(session.keys()))
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated

# ─── AI Prediction ────────────────────────────────────────────────────────────

def run_prediction(form_data):
    """Run prediction using the existing AI pipeline (or demo fallback if model fails)."""
    try:
        import sys
        sys.path.insert(0, os.path.dirname(__file__))
        import joblib
        import pandas as pd
        from explain_prediction import explain_prediction, generate_recommendations

        model_path = os.path.join(os.path.dirname(__file__), "data", "xgboost_model.pkl")
        if not os.path.exists(model_path):
            raise FileNotFoundError("Model not found, using demo mode")

        model = joblib.load(model_path)
        print("USING REAL MODEL:", model_path)

        features = [
            "Visibility(mi)", "Precipitation(in)", "Temperature(F)", "Humidity(%)",
            "Pressure(in)", "Wind_Speed(mph)", "Hour", "Month", "DayOfWeek",
            "Is_Night", "Junction", "Traffic_Signal", "Crossing", "Stop",
            "Distance(mi)", "Bad_Weather", "Rush_Hour", "Weekend",
            "Blackspot_Area", "Road_Complexity", "Weather_Severity"
        ]

        input_data = {
            "Visibility(mi)": float(form_data.get("visibility", 10)),
            "Precipitation(in)": float(form_data.get("precipitation", 0)),
            "Temperature(F)": float(form_data.get("temperature", 64)),
            "Humidity(%)": float(form_data.get("humidity", 60)),
            "Pressure(in)": float(form_data.get("pressure", 29.86)),
            "Wind_Speed(mph)": float(form_data.get("wind_speed", 0)),
            "Hour": int(form_data.get("hour", 12)),
            "Month": int(form_data.get("month", 6)),
            "DayOfWeek": int(form_data.get("day_of_week", 2)),
            "Is_Night": int(form_data.get("is_night", 0)),
            "Junction": int(form_data.get("junction", 0)),
            "Traffic_Signal": int(form_data.get("traffic_signal", 0)),
            "Crossing": int(form_data.get("crossing", 0)),
            "Stop": int(form_data.get("stop", 0)),
            "Distance(mi)": float(form_data.get("distance", 0.2)),
            "Blackspot_Area": int(form_data.get("blackspot_area", 0)),
        }

        input_data["Bad_Weather"] = int(input_data["Visibility(mi)"] < 2 or input_data["Precipitation(in)"] > 0.1)
        input_data["Rush_Hour"] = int((7 <= input_data["Hour"] <= 9) or (16 <= input_data["Hour"] <= 18))
        input_data["Weekend"] = int(input_data["DayOfWeek"] >= 5)
        input_data["Road_Complexity"] = (
            input_data["Junction"]
            + input_data["Traffic_Signal"]
            + input_data["Crossing"]
            + input_data["Stop"]
        )
        input_data["Weather_Severity"] = (
            (1 / (input_data["Visibility(mi)"] + 1)) * 3
            + input_data["Precipitation(in)"] * 2
            + input_data["Wind_Speed(mph)"] * 0.05
            + input_data["Humidity(%)"] * 0.01
        )

        df = pd.DataFrame([input_data])[features]
        prediction_idx = int(model.predict(df)[0])
        print("MODEL PREDICTION NUMBER:", prediction_idx)
        probabilities = {}
        risk_labels = {0: "Low Risk", 1: "Medium Risk", 2: "High Risk"}
        if hasattr(model, "predict_proba"):
            proba_values = model.predict_proba(df)[0].tolist()
            print("MODEL PREDICTION PROBABILITIES:", proba_values)
            classes = getattr(model, "classes_", list(range(len(proba_values))))
            for cls, value in zip(classes, proba_values):
                probabilities[risk_labels.get(int(cls), str(cls))] = round(float(value) * 100, 1)
        predicted_label = risk_labels[prediction_idx]

        explanations = explain_prediction(input_data, predicted_label)
        recommendations = generate_recommendations(predicted_label, explanations)
        print("PREDICTION CLASS:", predicted_label)
        print("EXPLANATION REASONS:", explanations)

        return predicted_label, explanations, recommendations, probabilities

    except Exception as e:
        import traceback
        print("REAL MODEL ERROR:", repr(e))
        traceback.print_exc()
        print("Using demo_prediction emergency fallback.")
        return demo_prediction(form_data)


def demo_prediction(form_data):
    """Demo mode when model file is not present."""
    from explain_prediction import explain_prediction, generate_recommendations

    print("USING DEMO FALLBACK")

    visibility = float(form_data.get("visibility", 8))
    precipitation = float(form_data.get("precipitation", 0))
    hour = int(form_data.get("hour", 12))
    junction = int(form_data.get("junction", 0))
    is_night = int(form_data.get("is_night", 0))
    blackspot = int(form_data.get("blackspot_area", 0))

    score = 0
    if visibility < 2: score += 2
    if precipitation > 0.1: score += 2
    if is_night: score += 1
    if junction: score += 1
    if blackspot: score += 2
    if 7 <= hour <= 9 or 16 <= hour <= 18: score += 1

    if score >= 5:
        predicted_label = "High Risk"
        probabilities = {"Low Risk": 5, "Medium Risk": 20, "High Risk": 75}
    elif score >= 2:
        predicted_label = "Medium Risk"
        probabilities = {"Low Risk": 20, "Medium Risk": 60, "High Risk": 20}
    else:
        predicted_label = "Low Risk"
        probabilities = {"Low Risk": 80, "Medium Risk": 15, "High Risk": 5}

    input_data = {
        "Visibility(mi)": visibility,
        "Precipitation(in)": precipitation,
        "Is_Night": is_night,
        "Junction": junction,
        "Traffic_Signal": int(form_data.get("traffic_signal", 0)),
        "Crossing": int(form_data.get("crossing", 0)),
        "Stop": int(form_data.get("stop", 0)),
        "Rush_Hour": int(7 <= hour <= 9 or 16 <= hour <= 18),
        "Weekend": int(int(form_data.get("day_of_week", 2)) >= 5),
    }

    explanations = explain_prediction(input_data, predicted_label)
    recommendations = generate_recommendations(predicted_label, explanations)
    print("PREDICTION CLASS:", predicted_label)
    print("PREDICTION PROBABILITIES:", probabilities)
    print("EXPLANATION REASONS:", explanations)

    return predicted_label, explanations, recommendations, probabilities

# ─── Landing Page ─────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")

# ─── Driver Routes ────────────────────────────────────────────────────────────

@app.route("/driver/login", methods=["GET", "POST"])
def driver_login():
    if request.method == "POST":
        login = clean_text(request.form.get("login", ""))
        password = clean_text(request.form.get("password", ""))
        conn = get_db()
        user = conn.execute(
            "SELECT * FROM users WHERE TRIM(email)=? OR TRIM(username)=?", (login, login)
        ).fetchone()
        conn.close()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["role"] = "driver"
            return redirect(url_for("driver_routes"))
        print("LOGIN FAILED role=driver identifier=", login, "row_found=", bool(user))
        flash("Invalid username/email or password.", "error")
    return render_template("driver/login.html")

@app.route("/driver/guest")
def driver_guest():
    session.clear()
    session["user_id"] = "guest"
    session["user_name"] = "Guest Driver"
    session["role"] = "driver"
    session["is_guest"] = True
    return redirect(url_for("driver_routes"))

@app.route("/driver/register", methods=["GET", "POST"])
def driver_register():
    if request.method == "POST":
        name     = clean_text(request.form.get("name", ""))
        username = clean_text(request.form.get("username", ""))
        email    = clean_text(request.form.get("email", ""))
        password = request.form.get("password", "")
        confirm  = request.form.get("confirm_password", "")

        if not name or not username or not email or not password:
            flash("All fields are required.", "error")
            return render_template("driver/register.html")
        if not all(ch.isalpha() or ch == '_' for ch in username):
            flash("Username may only contain letters and underscores — no numbers or special characters.", "error")
            return render_template("driver/register.html")
        if password != confirm:
            flash("Passwords do not match.", "error")
            return render_template("driver/register.html")
        if not valid_password(password):
            flash(PASSWORD_RULES_TEXT, "error")
            return render_template("driver/register.html")

        conn = get_db()
        try:
            conn.execute(
                "INSERT INTO users (name, username, email, password_hash) VALUES (?,?,?,?)",
                (name, username, email, generate_password_hash(password))
            )
            conn.commit()
            user_id = conn.execute("SELECT id FROM users WHERE email=?", (email,)).fetchone()["id"]
            conn.close()
            session.clear()
            session["user_id"] = user_id
            session["user_name"] = name
            session["role"] = "driver"
            return redirect(url_for("driver_routes"))
        except sqlite3.IntegrityError as e:
            conn.close()
            if "username" in str(e).lower():
                flash("Username already taken.", "error")
            else:
                flash("Email already registered.", "error")
    return render_template("driver/register.html")

@app.route("/driver/dashboard")
@driver_required
def driver_dashboard():
    conn = get_db()
    recent = conn.execute(
        "SELECT * FROM reports WHERE user_id=? ORDER BY created_at DESC LIMIT 5",
        (session["user_id"],)
    ).fetchall()
    conn.close()
    return render_template("driver/dashboard.html", reports=recent)

@app.route("/driver/predict", methods=["GET", "POST"])
@driver_required
def driver_predict():
    result = None
    if request.method == "POST":
        predicted_label, explanations, recommendations, probabilities = run_prediction(request.form)
        result = {
            "prediction": predicted_label,
            "probabilities": probabilities,
            "explanations": explanations,
            "recommendations": recommendations
        }
        # Save to DB
        conn = get_db()
        conn.execute(
            "INSERT INTO predictions (user_id, input_data, prediction, explanations, recommendations) VALUES (?,?,?,?,?)",
            (session["user_id"], json.dumps(dict(request.form)),
             predicted_label, json.dumps(explanations), json.dumps(recommendations))
        )
        conn.commit()
        conn.close()
    return render_template("driver/predict.html", result=result)

@app.route("/driver/report", methods=["GET", "POST"])
@driver_required
def driver_report():
    if request.method == "POST":
        if session.get("is_guest"):
            flash("Please create an account to submit a report.", "error")
            return redirect(url_for("driver_report"))
        photo_paths = save_uploaded_photos(request.files.getlist("photos"))
        conn = get_db()
        conn.execute(
            """INSERT INTO reports
               (user_id, reporter_name, location, description, latitude, longitude,
                risk_level, accident_time, weather, road_condition, junction_type, traffic_control, photo_paths)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (session["user_id"], session["user_name"],
             request.form.get("location"), request.form.get("description"),
             request.form.get("latitude") or None, request.form.get("longitude") or None,
             request.form.get("severity", "Unknown"),
             request.form.get("accident_time") or None,
             request.form.get("weather") or None,
             request.form.get("road_condition") or None,
             request.form.get("junction_type") or None,
             request.form.get("traffic_control") or None,
             json.dumps(photo_paths) if photo_paths else None)
        )
        conn.commit()
        conn.close()
        flash("Report submitted successfully!", "success")
        return redirect(url_for("driver_dashboard"))
    return render_template("driver/report.html")

@app.route("/driver/routes")
@driver_required
def driver_routes():
    spots = load_dbscan_blackspots()
    blackspot_warning = None
    if spots is None:
        spots = []
        blackspot_warning = "Blackspot data is not available yet."
    return render_template("driver/routes.html",
                           blackspots=spots,
                           blackspot_warning=blackspot_warning)

@app.route("/driver/map")
@driver_required
def driver_map():
    spots = load_dbscan_blackspots()
    if spots is None:
        spots = []
    map_path = os.path.join(os.path.dirname(__file__), "data", "blackspots_map.html")
    return render_template("driver/map.html",
                           blackspots=spots,
                           map_exists=os.path.exists(map_path))

@app.route("/driver/map/blackspots")
@driver_required
def driver_blackspots_map():
    map_path = os.path.join(os.path.dirname(__file__), "data", "blackspots_map.html")
    if not os.path.exists(map_path):
        return "Blackspot data has not been generated yet.", 404
    return send_file(map_path)

@app.route("/driver/logout")
def driver_logout():
    session.clear()
    return redirect(url_for("index"))

# ─── Authority Routes ─────────────────────────────────────────────────────────

@app.route("/authority/report", methods=["GET", "POST"])
@authority_required
def authority_report():
    if request.method == "POST":
        photo_paths = save_uploaded_photos(request.files.getlist("photos"))
        conn = get_db()
        conn.execute(
            """INSERT INTO reports
               (user_id, reporter_name, location, description, latitude, longitude,
                risk_level, accident_time, weather, road_condition, junction_type, traffic_control, photo_paths)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (None, session["authority_name"],
             request.form.get("location"), request.form.get("description"),
             request.form.get("latitude") or None, request.form.get("longitude") or None,
             request.form.get("severity", "Unknown"),
             request.form.get("accident_time") or None,
             request.form.get("weather") or None,
             request.form.get("road_condition") or None,
             request.form.get("junction_type") or None,
             request.form.get("traffic_control") or None,
             json.dumps(photo_paths) if photo_paths else None)
        )
        conn.commit()
        conn.close()
        flash("Report submitted successfully!", "success")
        return redirect(url_for("authority_dashboard"))
    return render_template("authority/report.html")

@app.route("/authority/login", methods=["GET", "POST"])
def authority_login():
    if request.method == "POST":
        mil_num = clean_text(request.form.get("military_number", ""))
        password = clean_text(request.form.get("password", ""))

        if not mil_num.isdigit() or not (5 <= len(mil_num) <= 6):
            print("LOGIN FAILED role=authority identifier=", mil_num, "row_found=", False)
            flash("Military Number must be numeric only and 5 to 6 digits.", "error")
            return render_template("authority/login.html")

        conn = get_db()
        auth = conn.execute("SELECT * FROM authorities WHERE TRIM(military_number)=?", (mil_num,)).fetchone()
        conn.close()
        if auth and (auth["status"] or "active").lower() != "active":
            print("LOGIN FAILED role=authority identifier=", mil_num, "row_found=", True)
            flash("This authority account is inactive or suspended.", "error")
            return render_template("authority/login.html")
        if auth and check_password_hash(auth["password_hash"], password):
            session.clear()
            session["authority_id"] = auth["id"]
            session["authority_name"] = auth["full_name"]
            session["role"] = "authority"
            return redirect(url_for("authority_dashboard"))
        print("LOGIN FAILED role=authority identifier=", mil_num, "row_found=", bool(auth))
        flash("Invalid Military Number or password.", "error")
    return render_template("authority/login.html")

@app.route("/authority/dashboard")
@authority_required
def authority_dashboard():
    conn = get_db()
    pending = conn.execute("SELECT COUNT(*) as cnt FROM reports WHERE status='Pending'").fetchone()["cnt"]
    verified = conn.execute("SELECT COUNT(*) as cnt FROM reports WHERE status='Verified'").fetchone()["cnt"]
    handled = conn.execute("SELECT COUNT(*) as cnt FROM reports WHERE status IN ('Resolved','Handled')").fetchone()["cnt"]
    total_reports = conn.execute("SELECT COUNT(*) as cnt FROM reports").fetchone()["cnt"]
    recent_reports = conn.execute("SELECT * FROM reports ORDER BY created_at DESC LIMIT 10").fetchall()
    conn.close()
    return render_template("authority/dashboard.html",
                           pending=pending, verified=verified, handled=handled,
                           total_reports=total_reports, recent_reports=recent_reports)

@app.route("/authority/reports")
@authority_required
def authority_reports():
    status_filter = request.args.get("status", "all")
    conn = get_db()
    if status_filter == "all":
        reports = conn.execute("SELECT * FROM reports ORDER BY created_at DESC").fetchall()
    elif status_filter == "Resolved":
        reports = conn.execute("SELECT * FROM reports WHERE status IN ('Resolved','Handled') ORDER BY created_at DESC").fetchall()
    else:
        reports = conn.execute("SELECT * FROM reports WHERE status=? ORDER BY created_at DESC", (status_filter,)).fetchall()
    conn.close()
    return render_template("authority/reports.html", reports=reports, current_filter=status_filter)

@app.route("/authority/reports/export")
@authority_required
def authority_reports_export():
    def format_report_date(value):
        if not value:
            return "N/A"
        value = str(value).strip()
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
            try:
                return datetime.strptime(value, fmt).strftime("%Y-%m-%d %H:%M")
            except ValueError:
                pass
        return value[:16] if value else "N/A"

    conn = get_db()
    reports = conn.execute(
        """SELECT id, reporter_name, location, description, risk_level, status,
                  accident_time, weather, road_condition, junction_type,
                  traffic_control, created_at
           FROM reports
           ORDER BY created_at DESC"""
    ).fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Report ID", "Driver/User", "Location", "Incident Type", "Severity",
        "Status", "Date Submitted", "Accident Time", "Weather",
        "Road Condition", "Traffic Control", "Description"
    ])
    for r in reports:
        writer.writerow([
            r["id"],
            r["reporter_name"] or "Anonymous",
            r["location"],
            r["junction_type"] or "N/A",
            r["risk_level"] or "N/A",
            "Resolved" if r["status"] == "Handled" else (r["status"] or "N/A"),
            format_report_date(r["created_at"]),
            format_report_date(r["accident_time"]),
            r["weather"] or "N/A",
            r["road_condition"] or "N/A",
            r["traffic_control"] or "N/A",
            r["description"] or "N/A"
        ])

    return Response(
        "\ufeff" + output.getvalue(),
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=authority_reports.csv"}
    )

@app.route("/authority/reports/export/pdf")
@authority_required
def authority_reports_export_pdf():
    def format_report_date(value):
        if not value:
            return "N/A"
        value = str(value).strip()
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
            try:
                return datetime.strptime(value, fmt).strftime("%Y-%m-%d %H:%M")
            except ValueError:
                pass
        return value[:16] if value else "N/A"

    def clean_pdf_text(value, width=None):
        text = str(value or "N/A").replace("\r", " ").replace("\n", " ")
        text = " ".join(text.split())
        if width and len(text) > width:
            return text[:width - 3] + "..."
        return text

    def pdf_escape(text):
        return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    def make_pdf(lines):
        page_width = 792
        page_height = 612
        margin = 36
        line_height = 12
        lines_per_page = int((page_height - (margin * 2)) / line_height)
        pages = [lines[i:i + lines_per_page] for i in range(0, len(lines), lines_per_page)] or [[]]

        objects = [
            b"<< /Type /Catalog /Pages 2 0 R >>",
            None,
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>",
        ]
        page_ids = []

        for page_lines in pages:
            content = [
                "BT",
                "/F1 8 Tf",
                "12 TL",
                f"{margin} {page_height - margin} Td",
            ]
            for line in page_lines:
                content.append(f"({pdf_escape(line)}) Tj")
                content.append("T*")
            content.append("ET")
            stream = "\n".join(content).encode("utf-8")
            content_id = len(objects) + 2
            page_id = len(objects) + 1
            page_ids.append(page_id)
            objects.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {page_width} {page_height}] /Resources << /Font << /F1 3 0 R >> >> /Contents {content_id} 0 R >>".encode("utf-8"))
            objects.append(b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n" + stream + b"\nendstream")

        kids = " ".join(f"{page_id} 0 R" for page_id in page_ids)
        objects[1] = f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>".encode("utf-8")

        pdf = io.BytesIO()
        pdf.write(b"%PDF-1.4\n")
        offsets = [0]
        for idx, obj in enumerate(objects, start=1):
            offsets.append(pdf.tell())
            pdf.write(f"{idx} 0 obj\n".encode("ascii"))
            pdf.write(obj)
            pdf.write(b"\nendobj\n")
        xref = pdf.tell()
        pdf.write(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
        pdf.write(b"0000000000 65535 f \n")
        for offset in offsets[1:]:
            pdf.write(f"{offset:010d} 00000 n \n".encode("ascii"))
        pdf.write(f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF".encode("ascii"))
        return pdf.getvalue()

    conn = get_db()
    reports = conn.execute(
        """SELECT id, reporter_name, location, description, risk_level, status,
                  junction_type, created_at
           FROM reports
           ORDER BY created_at DESC"""
    ).fetchall()
    conn.close()

    lines = [
        "BlackSpot AI Authority Reports",
        "Generated: " + datetime.now().strftime("%Y-%m-%d %H:%M"),
        "",
        "ID      Driver/User        Location                 Type           Severity     Status     Date Submitted",
        "-" * 112,
    ]

    for r in reports:
        lines.append(
            f"{str(r['id'])[:7]:<7} "
            f"{clean_pdf_text(r['reporter_name'] or 'Anonymous', 18):<18} "
            f"{clean_pdf_text(r['location'], 24):<24} "
            f"{clean_pdf_text(r['junction_type'], 14):<14} "
            f"{clean_pdf_text(r['risk_level'], 12):<12} "
            f"{clean_pdf_text('Resolved' if r['status'] == 'Handled' else r['status'], 10):<10} "
            f"{format_report_date(r['created_at']):<16}"
        )
        lines.append("        Description: " + clean_pdf_text(r["description"], 96))
        lines.append("")

    if not reports:
        lines.append("No reports found.")

    return Response(
        make_pdf(lines),
        mimetype="application/pdf",
        headers={"Content-Disposition": "attachment; filename=authority_reports.pdf"}
    )

@app.route("/authority/reports/<int:report_id>/update", methods=["POST"])
@authority_required
def update_report(report_id):
    new_status = request.form.get("status")
    note = request.form.get("note", "")
    conn = get_db()
    conn.execute(
        "UPDATE reports SET status=?, authority_note=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
        (new_status, note, report_id)
    )
    conn.commit()
    conn.close()
    return jsonify({"success": True})

@app.route("/authority/blackspots")
@authority_required
def authority_blackspots():
    spots = load_dbscan_blackspots()
    if spots is None:
        conn = get_db()
        spots = [dict(s) for s in conn.execute("SELECT * FROM blackspots").fetchall()]
        conn.close()
        spots = sort_blackspots(spots)
    map_path = os.path.join(os.path.dirname(__file__), "data", "blackspots_map.html")
    return render_template("authority/blackspots.html",
                           blackspots=spots,
                           map_exists=os.path.exists(map_path))

@app.route("/authority/blackspots/map")
@authority_required
def authority_blackspots_map():
    map_path = os.path.join(os.path.dirname(__file__), "data", "blackspots_map.html")
    if not os.path.exists(map_path):
        return "Blackspot map has not been generated yet.", 404
    return send_file(map_path)

@app.route("/authority/analytics")
@authority_required
def authority_analytics():
    conn = get_db()
    by_status = conn.execute(
        "SELECT status, COUNT(*) as cnt FROM reports GROUP BY status"
    ).fetchall()
    by_risk = conn.execute(
        "SELECT risk_level, COUNT(*) as cnt FROM reports GROUP BY risk_level"
    ).fetchall()
    monthly = conn.execute(
        "SELECT strftime('%Y-%m', created_at) as month, COUNT(*) as cnt FROM reports GROUP BY month ORDER BY month DESC LIMIT 12"
    ).fetchall()
    conn.close()
    return render_template("authority/analytics.html",
                           by_status=[dict(r) for r in by_status],
                           by_risk=[dict(r) for r in by_risk],
                           monthly=[dict(r) for r in monthly])

@app.route("/authority/logout")
def authority_logout():
    session.clear()
    return redirect(url_for("index"))

# ─── Admin Routes ─────────────────────────────────────────────────────────────

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = clean_text(request.form.get("username", ""))
        password = clean_text(request.form.get("password", ""))

        is_email = "@" in username
        has_letter = any(ch.isalpha() for ch in username)
        has_digit  = any(ch.isdigit() for ch in username)
        if not username or (not is_email and not (has_letter and has_digit)):
            print("LOGIN FAILED role=admin identifier=", username, "row_found=", False)
            flash("Admin username must contain both letters and numbers, or use the registered email.", "error")
            return render_template("admin/login.html")

        conn = get_db()
        admin = conn.execute("SELECT * FROM admins WHERE LOWER(TRIM(username))=LOWER(?) OR LOWER(TRIM(email))=LOWER(?)", (username, username)).fetchone()
        conn.close()
        if admin and check_password_hash(admin["password_hash"], password):
            session.clear()
            session["admin_id"] = admin["id"]
            session["admin_name"] = admin["name"]
            session["role"] = "admin"
            return redirect(url_for("admin_dashboard"))
        print("LOGIN FAILED role=admin identifier=", username, "row_found=", bool(admin))
        flash("Invalid username or password.", "error")
    return render_template("admin/login.html")

@app.route("/admin/dashboard")
@admin_required
def admin_dashboard():
    conn = get_db()
    users_count = conn.execute("SELECT COUNT(*) as cnt FROM users").fetchone()["cnt"]
    auth_count = conn.execute("SELECT COUNT(*) as cnt FROM authorities").fetchone()["cnt"]
    reports_count = conn.execute("SELECT COUNT(*) as cnt FROM reports").fetchone()["cnt"]
    preds_count = conn.execute("SELECT COUNT(*) as cnt FROM predictions").fetchone()["cnt"]
    recent_users = conn.execute("SELECT * FROM users ORDER BY created_at DESC LIMIT 8").fetchall()
    conn.close()
    return render_template("admin/dashboard.html",
                           users_count=users_count, auth_count=auth_count,
                           reports_count=reports_count, preds_count=preds_count,
                           recent_users=recent_users)

def get_admin_statistics():
    conn = get_db()
    stats = [
        ("Total Drivers", conn.execute("SELECT COUNT(*) as cnt FROM users").fetchone()["cnt"]),
        ("Total Authorities", conn.execute("SELECT COUNT(*) as cnt FROM authorities").fetchone()["cnt"]),
        ("Active Authorities", conn.execute("SELECT COUNT(*) as cnt FROM authorities WHERE LOWER(COALESCE(status, 'active'))='active'").fetchone()["cnt"]),
        ("Inactive Authorities", conn.execute("SELECT COUNT(*) as cnt FROM authorities WHERE LOWER(COALESCE(status, ''))='inactive'").fetchone()["cnt"]),
        ("Suspended Authorities", conn.execute("SELECT COUNT(*) as cnt FROM authorities WHERE LOWER(COALESCE(status, ''))='suspended'").fetchone()["cnt"]),
        ("Total Admins", conn.execute("SELECT COUNT(*) as cnt FROM admins").fetchone()["cnt"]),
        ("Total Accident Reports", conn.execute("SELECT COUNT(*) as cnt FROM reports").fetchone()["cnt"]),
        ("Pending Reports", conn.execute("SELECT COUNT(*) as cnt FROM reports WHERE status='Pending'").fetchone()["cnt"]),
        ("Under Review Reports", conn.execute("SELECT COUNT(*) as cnt FROM reports WHERE status='Under Review'").fetchone()["cnt"]),
        ("Resolved/Handled Reports", conn.execute("SELECT COUNT(*) as cnt FROM reports WHERE status IN ('Resolved', 'Handled')").fetchone()["cnt"]),
        ("Rejected Reports", conn.execute("SELECT COUNT(*) as cnt FROM reports WHERE status='Rejected'").fetchone()["cnt"]),
    ]
    if conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='predictions'").fetchone():
        stats.append(("Total Predictions", conn.execute("SELECT COUNT(*) as cnt FROM predictions").fetchone()["cnt"]))
    conn.close()
    return stats

@app.route("/admin/statistics/export")
@admin_required
def admin_statistics_export():
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["BlackSpot AI Admin Statistics Report"])
    writer.writerow(["Date Generated", generated_at])
    writer.writerow([])
    writer.writerow(["Statistic", "Value"])
    for label, value in get_admin_statistics():
        writer.writerow([label, value])
    return Response(
        "\ufeff" + output.getvalue(),
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=admin_statistics.csv"}
    )

@app.route("/admin/statistics/export/pdf")
@admin_required
def admin_statistics_export_pdf():
    def pdf_escape(text):
        return str(text).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    def make_pdf(lines):
        page_width = 612
        page_height = 792
        margin = 54
        line_height = 16
        content = [
            "BT",
            "/F1 11 Tf",
            "16 TL",
            f"{margin} {page_height - margin} Td",
        ]
        for line in lines:
            content.append(f"({pdf_escape(line)}) Tj")
            content.append("T*")
        content.append("ET")
        stream = "\n".join(content).encode("utf-8")
        objects = [
            b"<< /Type /Catalog /Pages 2 0 R >>",
            b"<< /Type /Pages /Kids [4 0 R] /Count 1 >>",
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>",
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {page_width} {page_height}] /Resources << /Font << /F1 3 0 R >> >> /Contents 5 0 R >>".encode("utf-8"),
            b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n" + stream + b"\nendstream",
        ]
        pdf = io.BytesIO()
        pdf.write(b"%PDF-1.4\n")
        offsets = [0]
        for idx, obj in enumerate(objects, start=1):
            offsets.append(pdf.tell())
            pdf.write(f"{idx} 0 obj\n".encode("ascii"))
            pdf.write(obj)
            pdf.write(b"\nendobj\n")
        xref = pdf.tell()
        pdf.write(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
        pdf.write(b"0000000000 65535 f \n")
        for offset in offsets[1:]:
            pdf.write(f"{offset:010d} 00000 n \n".encode("ascii"))
        pdf.write(f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF".encode("ascii"))
        return pdf.getvalue()

    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        "BlackSpot AI Admin Statistics Report",
        "Generated: " + generated_at,
        "",
        "Statistic                              Value",
        "-" * 48,
    ]
    for label, value in get_admin_statistics():
        lines.append(f"{label:<38} {value}")
    return Response(
        make_pdf(lines),
        mimetype="application/pdf",
        headers={"Content-Disposition": "attachment; filename=admin_statistics.pdf"}
    )

@app.route("/admin/users")
@admin_required
def admin_users():
    conn = get_db()
    users = conn.execute("SELECT * FROM users ORDER BY created_at DESC").fetchall()
    conn.close()
    return render_template("admin/users.html", users=users)

@app.route("/admin/authorities", methods=["GET", "POST"])
@admin_required
def admin_authorities():
    if request.method == "POST":
        full_name   = request.form.get("full_name", "").strip()
        mil_num     = request.form.get("military_number", "").strip()
        national_id = request.form.get("national_id", "").strip()
        department  = request.form.get("department", "").strip()
        email       = f"authority.{mil_num}@blackspotai.jo"
        password    = request.form.get("password", "")
        confirm     = request.form.get("confirm_password", "")
        status      = request.form.get("status", "active")

        if not full_name:
            flash("Full Name is required.", "error")
        elif len(full_name.split()) != 4:
            flash("Full Name must contain exactly 4 words (first, second, third, last name).", "error")
        elif not mil_num.isdigit() or not (5 <= len(mil_num) <= 6):
            flash("Military Number must be numeric only and 5 to 6 digits.", "error")
        elif not national_id.isdigit() or len(national_id) != 10:
            flash("National ID must be numeric only and exactly 10 digits.", "error")
        elif not valid_password(password):
            flash(PASSWORD_RULES_TEXT, "error")
        elif password != confirm:
            flash("Passwords do not match.", "error")
        else:
            conn = get_db()
            try:
                conn.execute(
                    "INSERT INTO authorities (full_name, military_number, national_id, department, email, password_hash, status) VALUES (?,?,?,?,?,?,?)",
                    (full_name, mil_num, national_id, department, email, generate_password_hash(password), status)
                )
                conn.commit()
                flash("Authority account created successfully.", "success")
            except sqlite3.IntegrityError:
                flash("Military Number or National ID already exists.", "error")
            finally:
                conn.close()

    conn = get_db()
    auths = conn.execute("SELECT * FROM authorities ORDER BY created_at DESC").fetchall()
    conn.close()
    return render_template("admin/authorities.html", authorities=auths)

@app.route("/admin/authorities/<int:authority_id>/status", methods=["POST"])
@admin_required
def admin_update_authority_status(authority_id):
    status = request.form.get("status", "active")
    if status not in ["active", "inactive", "suspended"]:
        flash("Invalid authority status.", "error")
        return redirect(url_for("admin_authorities"))
    conn = get_db()
    conn.execute("UPDATE authorities SET status=? WHERE id=?", (status, authority_id))
    conn.commit()
    conn.close()
    flash("Authority status updated.", "success")
    return redirect(url_for("admin_authorities"))

@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("index"))

# ─── Forgot / Reset Password ──────────────────────────────────────────────────

@app.route("/driver/forgot-password", methods=["GET", "POST"])
def driver_forgot_password():
    sent = False
    if request.method == "POST":
        identifier = clean_text(request.form.get("email", ""))
        conn = get_db()
        user = conn.execute(
            "SELECT id FROM users WHERE TRIM(email)=? OR TRIM(username)=?",
            (identifier, identifier)
        ).fetchone()
        conn.close()
        if user:
            sent = True
        else:
            flash("No driver account found with that email/username.", "error")
    return render_template("driver/forgot_password.html", sent=sent)

@app.route("/authority/forgot-password", methods=["GET", "POST"])
def authority_forgot_password():
    if request.method == "POST":
        full_name   = clean_text(request.form.get("full_name", ""))
        mil_num     = clean_text(request.form.get("military_number", ""))
        national_id = clean_text(request.form.get("national_id", ""))
        normalized_full_name = normalize_name(full_name)

        if not full_name:
            flash("Full Name is required.", "error")
            return render_template("authority/forgot_password.html")
        if len(full_name.split()) != 4:
            flash("Full Name must contain exactly 4 words (first, second, third, last name).", "error")
            return render_template("authority/forgot_password.html")
        if not mil_num.isdigit() or not (5 <= len(mil_num) <= 6):
            flash("Military Number must be numeric only and 5 to 6 digits.", "error")
            return render_template("authority/forgot_password.html")
        if not national_id.isdigit() or len(national_id) != 10:
            flash("National ID must be numeric only and exactly 10 digits.", "error")
            return render_template("authority/forgot_password.html")

        conn = get_db()
        candidates = conn.execute(
            "SELECT * FROM authorities WHERE TRIM(military_number)=? AND TRIM(national_id)=?",
            (mil_num, national_id)
        ).fetchall()
        conn.close()
        auth = next((row for row in candidates if normalize_name(row["full_name"]) == normalized_full_name), None)

        if auth:
            session["forgot_authority_id"] = auth["id"]
            return redirect(url_for("authority_reset_password"))
        flash("No authority account matches the provided information.", "error")
    return render_template("authority/forgot_password.html")

@app.route("/authority/reset-password", methods=["GET", "POST"])
def authority_reset_password():
    if "forgot_authority_id" not in session:
        return redirect(url_for("authority_forgot_password"))
    if request.method == "POST":
        new_pw  = request.form.get("new_password", "")
        confirm = request.form.get("confirm_password", "")
        if not valid_password(new_pw):
            flash(PASSWORD_RULES_TEXT, "error")
            return render_template("authority/reset_password.html")
        if new_pw != confirm:
            flash("Passwords do not match.", "error")
            return render_template("authority/reset_password.html")
        conn = get_db()
        conn.execute(
            "UPDATE authorities SET password_hash=? WHERE id=?",
            (generate_password_hash(new_pw), session["forgot_authority_id"])
        )
        conn.commit()
        conn.close()
        session.pop("forgot_authority_id", None)
        flash("Password updated successfully. Please log in.", "success")
        return redirect(url_for("authority_login"))
    return render_template("authority/reset_password.html")

@app.route("/admin/forgot-password", methods=["GET", "POST"])
def admin_forgot_password():
    if request.method == "POST":
        username = clean_text(request.form.get("username", ""))
        email = clean_text(request.form.get("email", ""))
        conn = get_db()
        admin = conn.execute(
            "SELECT id FROM admins WHERE TRIM(username)=? AND TRIM(email)=?", (username, email)
        ).fetchone()
        conn.close()
        if admin:
            session["forgot_admin_id"] = admin["id"]
            flash("Admin account verified. Please reset your password.", "success")
            return redirect(url_for("admin_reset_password"))
        else:
            flash("Invalid username or official email.", "error")
    return render_template("admin/forgot_password.html")

@app.route("/admin/reset-password", methods=["GET", "POST"])
def admin_reset_password():
    if "forgot_admin_id" not in session:
        return redirect(url_for("admin_forgot_password"))
    if request.method == "POST":
        new_pw = request.form.get("new_password", "")
        confirm = request.form.get("confirm_password", "")
        if not valid_password(new_pw):
            flash(PASSWORD_RULES_TEXT, "error")
            return render_template("admin/reset_password.html")
        if new_pw != confirm:
            flash("Passwords do not match.", "error")
            return render_template("admin/reset_password.html")
        conn = get_db()
        conn.execute(
            "UPDATE admins SET password_hash=? WHERE id=?",
            (generate_password_hash(new_pw), session["forgot_admin_id"])
        )
        conn.commit()
        conn.close()
        session.pop("forgot_admin_id", None)
        flash("Password updated successfully. Please log in.", "success")
        return redirect(url_for("admin_login"))
    return render_template("admin/reset_password.html")

# ─── API Endpoints ─────────────────────────────────────────────────────────────

@app.route("/api/predict", methods=["POST"])
def api_predict():
    data = request.get_json()
    predicted_label, explanations, recommendations, probabilities = run_prediction(data)
    return jsonify({
        "prediction": predicted_label,
        "probabilities": probabilities,
        "explanations": explanations,
        "recommendations": recommendations
    })

@app.route("/api/routes", methods=["POST"])
def api_routes():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "No JSON body"}), 400
    try:
        s_lat = float(data["start_lat"]); s_lng = float(data["start_lng"])
        e_lat = float(data["end_lat"]);   e_lng = float(data["end_lng"])
    except (KeyError, ValueError, TypeError):
        return jsonify({"error": "Invalid coordinates"}), 400

    # Fetch real DBSCAN blackspots
    spots = load_dbscan_blackspots()
    blackspot_warning = None
    if spots is None:
        spots = []
        blackspot_warning = "Blackspot data is not available yet."

    # Call OSRM public API
    osrm_url = (
        f"https://router.project-osrm.org/route/v1/driving/"
        f"{s_lng},{s_lat};{e_lng},{e_lat}"
        f"?alternatives=3&geometries=geojson&overview=full"
    )
    try:
        req = _urllib_req.Request(osrm_url, headers={"User-Agent": "BlackspotAI/1.0"})
        with _urllib_req.urlopen(req, timeout=12) as resp:
            osrm = json.loads(resp.read().decode())
    except Exception as exc:
        return jsonify({"error": f"Routing service unavailable: {exc}"}), 503

    if osrm.get("code") != "Ok" or not osrm.get("routes"):
        return jsonify({"error": "No route found between those points"}), 404

    threshold_m = 150
    routes_out = []
    for i, route in enumerate(osrm["routes"]):
        coords = route["geometry"]["coordinates"]  # [lon, lat] from OSRM
        step   = max(1, len(coords) // 300)        # sample ≤300 points
        nearby_spots = []
        risk_score   = 0
        highest_risk = "Safe"

        for spot in spots:
            min_dist = None
            for j in range(0, len(coords), step):
                lon, lat = coords[j]
                dist = haversine_m(lat, lon, spot["latitude"], spot["longitude"])
                if min_dist is None or dist < min_dist:
                    min_dist = dist
            if min_dist is not None and (
                (spot["risk_level"] == "High Risk" and min_dist <= 100)
                or (spot["risk_level"] != "High Risk" and min_dist <= threshold_m)
            ):
                risk_weight = {"High Risk": 5, "Medium Risk": 3, "Low Risk": 1}.get(spot["risk_level"], 1)
                distance_weight = 1 + ((threshold_m - min_dist) / threshold_m)
                severity_weight = 1 + (float(spot.get("severity") or 0) / 5)
                risk_score += risk_weight * distance_weight * severity_weight
                if _RISK_ORDER.get(spot["risk_level"], 0) > _RISK_ORDER.get(highest_risk, 0):
                    highest_risk = spot["risk_level"]
                nearby_spots.append({
                    "id":             spot["id"],
                    "cluster_id":     spot["cluster_id"],
                    "latitude":       spot["latitude"],
                    "longitude":      spot["longitude"],
                    "risk_level":     spot["risk_level"],
                    "severity":       spot["severity"],
                    "accident_count": spot["accident_count"],
                    "distance_m":     round(min_dist),
                })

        nearby_spots.sort(key=lambda s: (
            -_RISK_ORDER.get(s["risk_level"], 0),
            s["distance_m"]
        ))
        if highest_risk == "High Risk":
            route_risk = "High Risk"
        elif highest_risk == "Medium Risk":
            route_risk = "Medium Risk"
        else:
            route_risk = "Safe"

        routes_out.append({
            "index":              i,
            "duration":           round(route["duration"]),
            "distance":           round(route["distance"]),
            "geometry":           coords,
            "risk_level":         route_risk,
            "risk_score":         round(risk_score, 2),
            "highest_risk":       highest_risk,
            "threshold_m":        threshold_m,
            "nearby_count":       len(nearby_spots),
            "nearby_blackspots":  nearby_spots,
        })

    # Safest first
    routes_out.sort(key=lambda r: (r["risk_score"], r["duration"]))

    return jsonify({"routes": routes_out, "blackspots": spots, "warning": blackspot_warning})

_ACTION_PLANS = {
    "High Risk": [
        {
            "title": "Increase Warning Signs",
            "description": "Install additional reflective warning signs and rumble strips at the cluster perimeter. Ensure all approaches carry 50 m advance warning boards.",
        },
        {
            "title": "Deploy Patrol Unit",
            "description": "Assign a dedicated patrol unit to monitor this blackspot during peak hours (7–9 AM and 4–6 PM). Log every incident and escalate weekly.",
        },
        {
            "title": "Monitor Activity",
            "description": "Deploy speed-monitoring equipment and trigger an emergency review if the accident rate exceeds 3 incidents per week.",
        },
    ],
    "Medium Risk": [
        {
            "title": "Add Speed Bumps",
            "description": "Install two speed bumps at 30 m intervals on the approaches to the cluster and reduce the advisory speed limit by 20 km/h.",
        },
        {
            "title": "Improve Lighting",
            "description": "Assess and upgrade street lighting to the minimum 20 lux standard for all night-time approaches to the cluster.",
        },
        {
            "title": "Schedule Inspection",
            "description": "Schedule a road-safety inspection within 14 days covering road surface condition, lane markings, drainage, and sight lines.",
        },
    ],
    "Low Risk": [
        {
            "title": "Add Road Markings",
            "description": "Repaint lane markings, stop lines, and pedestrian crossings within the cluster area using durable thermoplastic material.",
        },
        {
            "title": "Community Awareness",
            "description": "Distribute road-safety awareness materials to local residents and nearby schools. Coordinate with the community liaison officer.",
        },
        {
            "title": "Routine Monitoring",
            "description": "Include in the monthly patrol review cycle. Reassess if the severity score exceeds 2.0 or incident frequency increases.",
        },
    ],
}

@app.route("/api/blackspot-action-plan/<int:spot_id>")
@authority_required
def api_blackspot_action_plan(spot_id):
    conn = get_db()
    spot = conn.execute("SELECT * FROM blackspots WHERE id=?", (spot_id,)).fetchone()
    conn.close()
    if not spot:
        spots = load_dbscan_blackspots() or []
        spot = next((s for s in spots if s["cluster_id"] == spot_id), None)
        if not spot:
            return jsonify({"error": "Blackspot not found"}), 404
    else:
        spot = dict(spot)
    actions = _ACTION_PLANS.get(spot["risk_level"], _ACTION_PLANS["Low Risk"])
    return jsonify({
        "id":            spot["id"],
        "cluster_id":    spot["cluster_id"],
        "latitude":      spot["latitude"],
        "longitude":     spot["longitude"],
        "risk_level":    spot["risk_level"],
        "severity":      spot["severity"],
        "accident_count": spot["accident_count"],
        "assigned":      spot.get("assigned", 0),
        "actions":       actions,
    })

@app.route("/api/blackspot/<int:spot_id>/assign", methods=["POST"])
@authority_required
def api_blackspot_assign(spot_id):
    conn = get_db()
    conn.execute("UPDATE blackspots SET assigned=1 WHERE id=?", (spot_id,))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

@app.route("/api/blackspots")
def api_blackspots():
    conn = get_db()
    spots = conn.execute("SELECT * FROM blackspots").fetchall()
    conn.close()
    return jsonify([dict(s) for s in spots])

if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
