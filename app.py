# app.py
from flask import Flask, request, jsonify, render_template
import os, time, requests

app = Flask(__name__, static_folder="static", template_folder="templates")

API_URL = "http://api.openweathermap.org/data/2.5/weather"
API_KEY = os.environ.get("OPENWEATHER_API_KEY", "YOUR_API_KEY_HERE")
CACHE_TTL = 300  # seconds

# Simple in-memory cache: { city_lower: (timestamp, data_dict) }
cache = {}

def fetch_from_openweather(city):
    """Call OpenWeather API and return parsed JSON or raise."""
    params = {"q": city, "appid": API_KEY, "units": "metric"}
    r = requests.get(API_URL, params=params, timeout=10)
    r.raise_for_status()
    data = r.json()
    # build a clean result
    return {
        "city": data.get("name"),
        "country": data.get("sys", {}).get("country"),
        "temperature": data.get("main", {}).get("temp"),
        "feels_like": data.get("main", {}).get("feels_like"),
        "humidity": data.get("main", {}).get("humidity"),
        "pressure": data.get("main", {}).get("pressure"),
        "wind_speed": data.get("wind", {}).get("speed"),
        "condition": data.get("weather", [{}])[0].get("description"),
        "icon": data.get("weather", [{}])[0].get("icon"),
    }

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/weather")
def get_weather():
    city = request.args.get("city", "").strip()
    if not city:
        return jsonify({"error": "City parameter required"}), 400

    key = city.lower()
    now = time.time()
    # serve from cache if fresh
    if key in cache:
        ts, data = cache[key]
        if now - ts < CACHE_TTL:
            data["_cached"] = True
            return jsonify(data)

    # fetch new data
    try:
        result = fetch_from_openweather(city)
    except requests.exceptions.HTTPError as e:
        # pass OpenWeather error message through
        code = e.response.status_code if e.response is not None else 500
        try:
            details = e.response.json()
        except Exception:
            details = {"message": str(e)}
        return jsonify({"error": "OpenWeather API error", "details": details}), code
    except requests.exceptions.RequestException as e:
        return jsonify({"error": "Network error", "details": str(e)}), 503

    # store in cache
    cache[key] = (now, result)
    result["_cached"] = False
    return jsonify(result)

if __name__ == "__main__":
    # debug True is fine for local dev; change for prod
    app.run(host="0.0.0.0", port=5000, debug=True)
