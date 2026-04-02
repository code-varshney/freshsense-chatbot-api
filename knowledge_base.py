"""
knowledge_base.py — Fruit facts, storage tips, freshness thresholds, daily tips.
"""

import random
from datetime import date, datetime, timezone

STORAGE_TIPS = {
    "apple":      "🍎 Store apples in the fridge (0–4°C). Keep away from other fruits — they emit ethylene gas.",
    "banana":     "🍌 Store bananas at room temp (18–21°C). Refrigerating turns the skin black but keeps the flesh fresh.",
    "mango":      "🥭 Unripe mangoes ripen best at room temp. Once ripe, refrigerate and consume within 5 days.",
    "orange":     "🍊 Oranges last 2–3 weeks in the fridge. Store in a mesh bag for airflow.",
    "grape":      "🍇 Keep grapes unwashed in the fridge. Wash only before eating to prevent mold.",
    "strawberry": "🍓 Store strawberries in a single layer in the fridge. Do not wash until ready to eat.",
    "watermelon": "🍉 Whole watermelons keep at room temp for 1–2 weeks. Cut pieces must be refrigerated.",
    "pineapple":  "🍍 Store whole pineapples at room temp for 1–2 days, then refrigerate cut pieces.",
    "pear":       "🍐 Ripen pears at room temp, then refrigerate. Ethylene-sensitive — keep away from apples.",
    "peach":      "🍑 Ripen at room temp, then refrigerate. Consume within 3–5 days of ripening.",
}

FRUIT_FACTS = {
    "apple":      "🍎 Apples are 25% air, which is why they float in water!",
    "banana":     "🍌 Bananas are technically berries, while strawberries are not!",
    "mango":      "🥭 Mangoes are the most consumed fruit in the world by volume.",
    "orange":     "🍊 Oranges were originally green — they turn orange only in cooler climates.",
    "grape":      "🍇 Grapes explode when microwaved due to their high water content.",
    "strawberry": "🍓 Strawberries are the only fruit with seeds on the outside.",
    "watermelon": "🍉 Watermelons are 92% water and belong to the cucumber family.",
    "pineapple":  "🍍 Pineapples contain bromelain, an enzyme that breaks down proteins.",
    "pear":       "🍐 Pears ripen from the inside out — check the neck, not the body.",
    "peach":      "🍑 Peaches and almonds are cousins — both belong to the Prunus family.",
}

DAILY_TIPS = [
    "💡 Tip: Ethylene gas from apples can ripen (or spoil) nearby fruits faster. Store them separately!",
    "💡 Tip: CO₂ levels above 400 ppm in a storage area indicate active fermentation — check your fruit!",
    "💡 Tip: High humidity (>80%) accelerates mold growth. Keep storage areas well-ventilated.",
    "💡 Tip: Ethanol above 200 ppm is a strong indicator of fermentation and spoilage.",
    "💡 Tip: Fruits stored below 10°C slow down ripening significantly.",
    "💡 Tip: Never store tomatoes in the fridge — cold breaks down their flavor compounds.",
    "💡 Tip: A fruit that smells fermented or alcoholic is already spoiling internally.",
    "💡 Tip: Washing fruits before storage introduces moisture that speeds up decay.",
    "💡 Tip: LED color in FreshSense: 🟢 Green = Fresh, 🔴 Red = Spoiled.",
    "💡 Tip: Temperature spikes above 30°C dramatically accelerate ethylene production in fruits.",
]

THRESHOLDS = {
    "ethanol_warn":  200,   # ppm
    "ethanol_alert": 400,   # ppm
    "co2_warn":      400,   # ppm
    "co2_alert":     600,   # ppm
    "temp_warn":     30,    # °C
    "humidity_warn": 80,    # %
}

CAPABILITIES = """🤖 Here's what I can do:
• 🍓 Check fruit freshness (sensor data + ML prediction)
• 🌡️ Report real-time sensor values (Temp, Humidity, CO₂, Ethanol)
• 📦 Give fruit storage tips
• 🔬 Share fruit science facts
• ⚠️ Alert you when spoilage thresholds are crossed
• 💡 Share a daily freshness tip
• 📜 Show your last 5 queries
Type "help" anytime to see this list again."""


def get_daily_tip() -> str:
    """Returns a deterministic daily tip based on the current date (UTC)."""
    idx = datetime.now(timezone.utc).date().toordinal() % len(DAILY_TIPS)
    return DAILY_TIPS[idx]


def get_storage_tip(fruit: str) -> str:
    key = fruit.lower().strip()
    return STORAGE_TIPS.get(key, f"🍽️ I don't have specific storage tips for '{fruit}' yet. Generally, keep fruits cool, dry, and away from direct sunlight.")


def get_fruit_fact(fruit: str) -> str:
    key = fruit.lower().strip()
    return FRUIT_FACTS.get(key, f"🔍 I don't have a specific fact for '{fruit}' yet, but it's definitely worth researching!")


def check_thresholds(sensor: dict) -> list:
    """Returns a list of alert strings based on sensor readings."""
    alerts = []
    eth = sensor.get("ethanol", 0)
    co2 = sensor.get("co2", 0)
    temp = sensor.get("temperature", 0)
    hum = sensor.get("humidity", 0)

    if eth >= THRESHOLDS["ethanol_alert"]:
        alerts.append(f"🚨 CRITICAL: Ethanol is {eth} ppm (>{THRESHOLDS['ethanol_alert']} ppm) — severe spoilage detected!")
    elif eth >= THRESHOLDS["ethanol_warn"]:
        alerts.append(f"⚠️ WARNING: Ethanol is {eth} ppm (>{THRESHOLDS['ethanol_warn']} ppm) — early spoilage signs.")

    if co2 >= THRESHOLDS["co2_alert"]:
        alerts.append(f"🚨 CRITICAL: CO₂ is {co2} ppm (>{THRESHOLDS['co2_alert']} ppm) — active fermentation!")
    elif co2 >= THRESHOLDS["co2_warn"]:
        alerts.append(f"⚠️ WARNING: CO₂ is {co2} ppm (>{THRESHOLDS['co2_warn']} ppm) — elevated gas levels.")

    if temp >= THRESHOLDS["temp_warn"]:
        alerts.append(f"🌡️ WARNING: Temperature is {temp}°C — too warm, speeds up spoilage.")

    if hum >= THRESHOLDS["humidity_warn"]:
        alerts.append(f"💧 WARNING: Humidity is {hum}% — high moisture increases mold risk.")

    return alerts
