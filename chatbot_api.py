"""
chatbot_api.py — FreshSense AI Chatbot Backend
Flask API: Intent routing → Firebase sensor fetch → ML prediction → Response
"""

from flask import Flask, request, jsonify
import firebase_admin
from firebase_admin import credentials, db
import joblib
import numpy as np
import re
from collections import deque
from knowledge_base import (
    get_storage_tip, get_fruit_fact, get_daily_tip,
    check_thresholds, CAPABILITIES
)

# ── App & Firebase init ────────────────────────────────────────────────────────
app = Flask(__name__)

cred = credentials.Certificate("serviceAccountKey.json")   # ← replace with your key path
firebase_admin.initialize_app(cred, {
    "databaseURL": "https://fresh-sense-ai-default-rtdb.firebaseio.com/"  # ← replace
})

# ── ML model (scikit-learn pipeline: scaler + classifier) ─────────────────────
model = joblib.load("freshness_model.pkl")   # ← replace with your model path

# ── In-memory history (last 5 per session; keyed by session_id) ───────────────
_history: dict[str, deque] = {}

KNOWN_FRUITS = [
    "apple", "banana", "mango", "orange", "grape",
    "strawberry", "watermelon", "pineapple", "pear", "peach"
]

FRUIT_EMOJI = {
    "apple": "🍎", "banana": "🍌", "mango": "🥭", "orange": "🍊",
    "grape": "🍇", "strawberry": "🍓", "watermelon": "🍉",
    "pineapple": "🍍", "pear": "🍐", "peach": "🍑",
}

# ── Firebase helpers ───────────────────────────────────────────────────────────
def fetch_sensor_data() -> dict:
    """Reads latest sensor snapshot from Firebase Realtime DB."""
    ref = db.reference("/sensor/latest")
    data = ref.get()
    if not data:
        return {}
    return {
        "temperature": float(data.get("temperature", 0)),
        "humidity":    float(data.get("humidity", 0)),
        "co2":         float(data.get("co2", 0)),
        "ethanol":     float(data.get("ethanol", 0)),
        "led":         str(data.get("led", "unknown")),
    }


def run_ml_prediction(sensor: dict) -> str:
    """Returns 'Fresh 🟢' or 'Spoiled 🔴' from the ML model."""
    features = np.array([[
        sensor["temperature"],
        sensor["humidity"],
        sensor["co2"],
        sensor["ethanol"],
    ]])
    label = model.predict(features)[0]
    return "Fresh 🟢" if str(label).lower() in ("good", "fresh", "0") else "Spoiled 🔴"


def format_sensor_block(sensor: dict) -> str:
    return (
        f"🌡️ Temp: {sensor['temperature']}°C  "
        f"💧 Humidity: {sensor['humidity']}%  "
        f"🌫️ CO₂: {sensor['co2']} ppm  "
        f"🧪 Ethanol: {sensor['ethanol']} ppm  "
        f"💡 LED: {sensor['led']}"
    )

# ── Intent detection ───────────────────────────────────────────────────────────
INTENT_KEYWORDS = {
    "freshness_check": ["fresh", "spoil", "good", "bad", "rotten", "status", "how is", "how's", "check"],
    "sensor_data": ["temperature", "temp", "humidity", "co2", "ethanol", "sensor", "reading", "value"],
    "storage_tip": ["store", "storage", "keep", "preserve", "refrigerat"],
    "fruit_fact": ["fact", "tell me about", "science", "why", "what is"],
    "spoilage_alert": ["warn", "alert", "threshold", "notify", "spoilage start"],
    "daily_tip": ["tip", "daily", "advice"],
    "help": ["help", "what can you", "capabilities", "feature"],
    "history": ["history", "last", "previous", "recent queries"],
}

def detect_fruit(text: str) -> str | None:
    t = text.lower()
    for f in KNOWN_FRUITS:
        if f in t:
            return f
    return None


def detect_intent(text: str) -> str:
    """Detects user intent from text using keyword matching."""
    t = text.lower()
    for intent, keywords in INTENT_KEYWORDS.items():
        if any(w in t for w in keywords):
            return intent
    return "fallback"

# ── Intent handlers ────────────────────────────────────────────────────────────
def handle_freshness_check(fruit: str | None) -> str:
    sensor = fetch_sensor_data()
    if not sensor:
        return "⚠️ Could not reach the sensor. Please check your ESP32 connection."

    prediction = run_ml_prediction(sensor)
    alerts = check_thresholds(sensor)
    emoji = FRUIT_EMOJI.get(fruit, "🍽️") if fruit else "🍽️"
    label = fruit.capitalize() if fruit else "Fruit"

    lines = [f"{emoji} {label} is {prediction}.", format_sensor_block(sensor)]
    if alerts:
        lines.append("\n" + "\n".join(alerts))
    return "\n".join(lines)


def handle_sensor_data(text: str) -> str:
    sensor = fetch_sensor_data()
    if not sensor:
        return "⚠️ Sensor data unavailable. Check ESP32 / Firebase connection."

    t = text.lower()
    if "temp" in t:
        return f"🌡️ Current temperature: {sensor['temperature']}°C"
    if "humid" in t:
        return f"💧 Current humidity: {sensor['humidity']}%"
    if "co2" in t:
        return f"🌫️ Current CO₂: {sensor['co2']} ppm"
    if "ethanol" in t:
        return f"🧪 Current ethanol: {sensor['ethanol']} ppm"
    if "led" in t:
        return f"💡 LED status: {sensor['led']}"
    return f"📊 All sensor readings:\n{format_sensor_block(sensor)}"


def handle_spoilage_alert() -> str:
    sensor = fetch_sensor_data()
    if not sensor:
        return "⚠️ Cannot check thresholds — sensor data unavailable."
    alerts = check_thresholds(sensor)
    if alerts:
        return "🚨 Active Alerts:\n" + "\n".join(alerts)
    return "✅ All sensor values are within safe limits. No spoilage alerts right now."


def handle_history(session_id: str) -> str:
    hist = _history.get(session_id)
    if not hist:
        return "📜 No query history yet for this session."
    lines = [f"{i+1}. {q}" for i, q in enumerate(hist)]
    return "📜 Last queries:\n" + "\n".join(lines)

# ── Main chat endpoint ─────────────────────────────────────────────────────────
@app.route("/chat", methods=["POST"])
def chat():
    body = request.get_json(force=True)
    user_msg: str = body.get("message", "").strip()
    session_id: str = body.get("session_id", "default")

    if not user_msg:
        return jsonify({"reply": "Please type a message."})

    # Update history
    if session_id not in _history:
        _history[session_id] = deque(maxlen=5)
    _history[session_id].append(user_msg)

    intent = detect_intent(user_msg)
    fruit  = detect_fruit(user_msg)
    f = fruit or "fruit"

    dispatch = {
        "freshness_check": lambda: handle_freshness_check(fruit),
        "sensor_data":     lambda: handle_sensor_data(user_msg),
        "storage_tip":     lambda: get_storage_tip(f),
        "fruit_fact":      lambda: get_fruit_fact(f),
        "spoilage_alert":  lambda: handle_spoilage_alert(),
        "daily_tip":       lambda: get_daily_tip(),
        "help":            lambda: CAPABILITIES,
        "history":         lambda: handle_history(session_id),
    }

    reply = dispatch.get(
        intent,
        lambda: "🤔 I'm not sure about that. Try asking me about fruit freshness, sensor values, or storage tips. Type 'help' to see what I can do!"
    )()

    return jsonify({"reply": reply, "intent": intent})


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "FreshSense Chatbot API"})


if __name__ == "__main__":
    app.run(debug=False, port=5001)
