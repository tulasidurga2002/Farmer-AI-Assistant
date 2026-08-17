from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3
import os
import requests
from dotenv import load_dotenv
from google import genai


# ============================================================
# App Setup
# ============================================================

app = Flask(__name__)

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


# ============================================================
# Database Setup
# ============================================================

DATABASE = os.path.join(
    
    app.root_path,
    "database",
    "farmer_ai.db"
)

# Create database folder if it does not exist
os.makedirs(os.path.dirname(DATABASE), exist_ok=True)


def init_db():
    """Create the users table if it does not exist."""

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fullname TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL,
            password TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

    print("Database initialized successfully.")


# Initialize database when application starts
init_db()


# ============================================================
# Home
# ============================================================

@app.route("/")
def home():
    return render_template("index.html")


# ============================================================
# Login
# ============================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()

        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        )

        user = cursor.fetchone()

        conn.close()

        if user:
            return redirect(url_for("dashboard"))

        return "Invalid Email or Password!"

    return render_template("login.html")


# ============================================================
# Signup
# ============================================================

@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":

        fullname = request.form.get("fullname", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "").strip()
        confirm_password = request.form.get(
            "confirm_password",
            ""
        ).strip()

        # Check required fields
        if not fullname or not email or not phone or not password:
            return "Please fill all required fields!"

        # Check password confirmation
        if password != confirm_password:
            return "Passwords do not match!"

        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()

        # Check existing email
        cursor.execute(
            "SELECT * FROM users WHERE email=?",
            (email,)
        )

        existing_user = cursor.fetchone()

        if existing_user:
            conn.close()
            return "Email already exists!"

        # Insert new user
        cursor.execute(
            """
            INSERT INTO users
            (fullname, email, phone, password)
            VALUES (?, ?, ?, ?)
            """,
            (fullname, email, phone, password)
        )

        conn.commit()
        conn.close()

        return redirect(url_for("login"))

    return render_template("signup.html")


# ============================================================
# Forgot Password
# ============================================================

@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():

    message = None
    error = None

    if request.method == "POST":

        email = request.form.get("email", "").strip()
        new_password = request.form.get(
            "new_password",
            ""
        ).strip()

        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email=?",
            (email,)
        )

        user = cursor.fetchone()

        if user:

            cursor.execute(
                "UPDATE users SET password=? WHERE email=?",
                (new_password, email)
            )

            conn.commit()

            message = (
                "Password updated successfully! "
                "You can now login."
            )

        else:

            error = "Email address not found."

        conn.close()

    return render_template(
        "forgot_password.html",
        message=message,
        error=error
    )


# ============================================================
# Dashboard
# ============================================================

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


# ============================================================
# Chatbot Page
# ============================================================

@app.route("/chatbot")
def chatbot():
    return render_template("chatbot.html")


# ============================================================
# AI Chat API
# ============================================================

@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True) or {}

    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({
            "reply": "Please enter a question."
        })

    try:

        prompt = f"""
You are Farmer AI Assistant.

Answer the farmer's question in ONLY 1 or 2 short lines.
Do not write paragraphs.
Do not give long explanations.
Do not use numbered lists.
Use simple English.
Give only the most useful answer.

Farmer's question:
{user_message}
"""

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        return jsonify({
            "reply": response.text.strip()
        })

    except Exception as e:

        print("Gemini Error:", e)

        return jsonify({
            "reply": "Sorry, I couldn't process your request right now."
        }), 500


# ============================================================
# Crop Recommendation
# ============================================================

@app.route("/crop", methods=["GET"])
def crop():
    return render_template("crop.html")


@app.route("/crop-recommendation", methods=["POST"])
def crop_recommendation():

    data = request.get_json(silent=True) or {}

    soil = data.get("soil", "").strip()
    location = data.get("location", "").strip()
    season = data.get("season", "").strip()

    if not soil or not location or not season:
        return jsonify({
            "error": "Please enter all details."
        })

    try:

        prompt = f"""
You are Farmer AI, an agriculture assistant.

Suggest the most suitable crop for a farmer.

Soil type: {soil}
Location: {location}
Season: {season}

Give ONLY a short answer in 1 or 2 lines.
Do not give a paragraph.
Mention the recommended crop and one short reason.
"""

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        return jsonify({
            "recommendation": response.text.strip()
        })

    except Exception as e:

        print("Crop Recommendation Error:", e)

        return jsonify({
            "error": "Unable to get crop recommendation."
        }), 500


# ============================================================
# Weather
# ============================================================

@app.route("/weather", methods=["GET", "POST"])
def weather():

    weather_info = None
    error = None

    if request.method == "POST":

        location = request.form.get(
            "location",
            ""
        ).strip()

        try:

            # Find location coordinates
            geo_url = (
                "https://geocoding-api.open-meteo.com/v1/search"
            )

            geo_response = requests.get(
                geo_url,
                params={
                    "name": location,
                    "count": 1,
                    "language": "en",
                    "format": "json"
                },
                timeout=10
            )

            geo_response.raise_for_status()

            geo_data = geo_response.json()

            if "results" not in geo_data:

                error = (
                    "Location not found. "
                    "Please enter a valid location."
                )

            else:

                place = geo_data["results"][0]

                latitude = place["latitude"]
                longitude = place["longitude"]
                city_name = place["name"]

                # Get current weather
                weather_url = (
                    "https://api.open-meteo.com/v1/forecast"
                )

                weather_response = requests.get(
                    weather_url,
                    params={
                        "latitude": latitude,
                        "longitude": longitude,
                        "current": (
                            "temperature_2m,"
                            "relative_humidity_2m,"
                            "wind_speed_10m"
                        ),
                        "timezone": "auto"
                    },
                    timeout=10
                )

                weather_response.raise_for_status()

                data = weather_response.json()

                current = data["current"]

                weather_info = {
                    "location": city_name,
                    "temperature": current[
                        "temperature_2m"
                    ],
                    "humidity": current[
                        "relative_humidity_2m"
                    ],
                    "wind": current[
                        "wind_speed_10m"
                    ]
                }

        except Exception as e:

            print("Weather Error:", e)

            error = (
                "Unable to get weather information right now."
            )

    return render_template(
        "weather.html",
        weather=weather_info,
        error=error
    )


# ============================================================
# Disease Detection
# ============================================================

@app.route("/disease", methods=["GET", "POST"])
def disease():

    result = None

    if request.method == "POST":

        crop_name = request.form.get(
            "crop_name",
            ""
        ).strip()

        symptoms = request.form.get(
            "symptoms",
            ""
        ).strip()

        prompt = f"""
You are Farmer AI, an agriculture assistant.

Crop: {crop_name}
Symptoms: {symptoms}

Identify the most likely crop disease.

IMPORTANT:
- Give only the disease name and a very short suggestion.
- Maximum 2 lines.
- Do not give a paragraph.
- Do not use bullet points.
- If the symptoms are not enough to identify the disease, say:
"More information is needed to identify the disease."
"""

        try:

            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )

            result = response.text.strip()

        except Exception as e:

            print("Disease Detection Error:", e)

            result = (
                "Sorry, I could not detect the disease right now."
            )

    return render_template(
        "disease.html",
        result=result
    )


# ============================================================
# Market Prices
# ============================================================

@app.route("/market", methods=["GET", "POST"])
def market():

    result = None

    if request.method == "POST":

        crop_name = request.form.get(
            "crop_name",
            ""
        ).strip()

        location = request.form.get(
            "location",
            ""
        ).strip()

        prompt = f"""
You are Farmer AI, an agriculture assistant.

Crop: {crop_name}
Market location: {location}

Provide a brief market-price response.

IMPORTANT:
- Give only 1 or 2 short lines.
- Do not give a paragraph.
- Do not use bullet points.
- If you do not have reliable current price data,
  clearly say that the current price should be
  verified from a local market or official source.
- Do not invent an exact current price.
"""

        try:

            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )

            result = response.text.strip()

        except Exception as e:

            print("Market Price Error:", e)

            result = (
                "Sorry, I could not get market information right now."
            )

    return render_template(
        "market.html",
        result=result
    )


# ============================================================
# Government Schemes
# ============================================================

@app.route("/schemes", methods=["GET", "POST"])
def schemes():

    result = None

    if request.method == "POST":

        scheme = request.form.get(
            "scheme",
            ""
        ).strip()

        prompt = f"""
You are Farmer AI, an agriculture assistant
for Indian farmers.

Government scheme or topic:
{scheme}

Give a simple explanation.

IMPORTANT:
- Explain what the scheme is.
- Mention the main benefit.
- Give only ONE or TWO short lines.
- Do not write a paragraph.
- Do not use bullet points.
- Do not invent eligibility, amount, dates,
  or application details.
- If current information is uncertain,
  tell the farmer to verify it on the
  official government website.
"""

        try:

            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )

            result = response.text.strip()

        except Exception as e:

            print("Government Scheme Error:", e)

            result = (
                "Sorry, I could not get scheme information right now."
            )

    return render_template(
        "schemes.html",
        result=result
    )


# ============================================================
# Logout
# ============================================================

@app.route("/logout")
def logout():
    return redirect(url_for("home"))


# ============================================================
# Run Application
# ============================================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )
