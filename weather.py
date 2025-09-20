# weather.py
# Simple weather app using OpenWeather API.

import os
import requests

API_URL = "http://api.openweathermap.org/data/2.5/weather"

def main():
    # Get API key
    api_key = os.environ.get("OPENWEATHER_API_KEY", "YOUR_API_KEY_HERE")
    if api_key == "YOUR_API_KEY_HERE":
        print("⚠️  Warning: No API key set. Please set OPENWEATHER_API_KEY.")
    
    # Ask user for city
    city = input("Enter city name: ").strip()
    if not city:
        print("No city entered, exiting.")
        return

    # Build URL
    url = f"{API_URL}?q={city}&appid={api_key}&units=metric"

    try:
        response = requests.get(url, timeout=10)
    except Exception as e:
        print("Network error:", e)
        return

    if response.status_code == 200:
        data = response.json()
        name = data.get("name", "Unknown")
        country = data.get("sys", {}).get("country", "")
        temp = data.get("main", {}).get("temp", "N/A")
        desc = data.get("weather", [{}])[0].get("description", "N/A")

        print(f"\nWeather in {name}, {country}:")
        print(f"Temperature: {temp} °C")
        print(f"Condition: {desc}")
    else:
        print("Error:", response.status_code, response.text)

if __name__ == "__main__":
    main()
