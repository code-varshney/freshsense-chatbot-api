# FreshSense AI — Chatbot Module
**by SolveSphere · Freshness Intelligence**

---

## Architecture

```
ESP32 (DHT11 + MQ sensors)
        │  MQTT / HTTP
        ▼
  Firebase Realtime DB  ──►  chatbot_api.py (Flask)  ──►  Android App
        │                          │
        │                    freshness_model.pkl
        │                    knowledge_base.py
        └──────────────────────────────────────────────────────────────
```

---

## Files

| File | Purpose |
|------|---------|
| `chatbot_api.py` | Flask backend — intent routing, Firebase fetch, ML prediction |
| `knowledge_base.py` | Storage tips, fruit facts, thresholds, daily tips |
| `ChatbotActivity.java` | Android chat screen (OkHttp API calls) |
| `ChatAdapter.java` | RecyclerView adapter for chat bubbles |
| `ChatMessage.java` | Message model (user / bot types) |
| `activity_chatbot.xml` | Main chat screen layout with SolveSphere header |
| `item_bubble_user.xml` | Right-aligned green user bubble |
| `item_bubble_bot.xml` | Left-aligned white bot bubble |
| `bg_bubble_user.xml` | User bubble drawable |
| `bg_bubble_bot.xml` | Bot bubble drawable |
| `bg_input_field.xml` | Input field drawable |

---

## Setup

### Backend
```bash
pip install -r requirements.txt
```

1. Place your Firebase `serviceAccountKey.json` in the `Chatbot/` folder.
2. Update `databaseURL` in `chatbot_api.py` with your Firebase project URL.
3. Place your trained `freshness_model.pkl` (scikit-learn pipeline) in `Chatbot/`.
4. Run:
```bash
python chatbot_api.py
```
Server starts at `http://localhost:5001`

### Firebase DB Structure Expected
```json
{
  "sensor": {
    "latest": {
      "temperature": 24.5,
      "humidity": 65,
      "co2": 380,
      "ethanol": 145,
      "led": "GREEN"
    }
  }
}
```

### Android
1. Copy Java files to your `chatbot` package.
2. Copy XML layouts to `res/layout/`.
3. Copy drawable XMLs to `res/drawable/`.
4. Add to `AndroidManifest.xml`:
```xml
<activity android:name=".chatbot.ChatbotActivity" />
```
5. Add OkHttp to `build.gradle`:
```gradle
implementation 'com.squareup.okhttp3:okhttp:4.12.0'
```
6. Update `API_URL` in `ChatbotActivity.java`:
   - Emulator: `http://10.0.2.2:5001/chat`
   - Physical device: `http://<your-PC-IP>:5001/chat`

---

## Supported Intents

| User Says | Intent | Response |
|-----------|--------|----------|
| "Is my banana fresh?" | `freshness_check` | Sensor values + ML prediction |
| "What's the temperature?" | `sensor_data` | Current DHT11 reading |
| "How do I store apples?" | `storage_tip` | Storage tip for apple |
| "Tell me a fact about mangoes" | `fruit_fact` | Mango science fact |
| "Warn me if spoilage starts" | `spoilage_alert` | Live threshold check |
| "Daily tip" | `daily_tip` | Today's freshness tip |
| "Help" | `help` | Capabilities list |
| "Show history" | `history` | Last 5 queries |
| Anything else | `fallback` | Friendly redirect message |

---

## Alert Thresholds

| Sensor | Warning | Critical |
|--------|---------|----------|
| Ethanol | > 200 ppm | > 400 ppm |
| CO₂ | > 400 ppm | > 600 ppm |
| Temperature | > 30°C | — |
| Humidity | > 80% | — |

---

## Example Conversation

```
User:  How's the banana?
Bot:   🍌 Banana is Fresh 🟢.
       🌡️ Temp: 24°C  💧 Humidity: 65%  🌫️ CO₂: 365 ppm  🧪 Ethanol: 120 ppm  💡 LED: GREEN

User:  Warn me if spoilage starts
Bot:   ✅ All sensor values are within safe limits. No spoilage alerts right now.

User:  How do I store apples?
Bot:   🍎 Store apples in the fridge (0–4°C). Keep away from other fruits — they emit ethylene gas.

User:  Daily tip
Bot:   💡 Tip: Ethylene gas from apples can ripen (or spoil) nearby fruits faster. Store them separately!
```
