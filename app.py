# app.py
from flask import Flask, render_template, request, jsonify
import requests
import os

app = Flask(__name__)

# Use Open-Meteo API (free, no API key required)
def get_weather(city):
    # Geocoding API to get lat/lon from city name
    geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=en&format=json"
    geo_response = requests.get(geo_url)
    geo_data = geo_response.json()
    
    if "results" not in geo_data:
        return None
    
    lat = geo_data["results"][0]["latitude"]
    lon = geo_data["results"][0]["longitude"]
    location = geo_data["results"][0]["name"]
    country = geo_data["results"][0].get("country", "")
    
    # Weather API
    weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m&daily=temperature_2m_max,temperature_2m_min&timezone=auto"
    weather_response = requests.get(weather_url)
    weather_data = weather_response.json()
    
    return {
        "location": f"{location}, {country}",
        "current": weather_data["current"],
        "daily": weather_data["daily"]
    }

@app.route("/", methods=["GET", "POST"])
def index():
    weather = None
    error = None
    city = ""
    
    if request.method == "POST":
        city = request.form.get("city", "").strip()
        if city:
            try:
                weather = get_weather(city)
                if not weather:
                    error = f"City '{city}' not found. Please try again."
            except Exception as e:
                error = f"Error fetching weather data: {str(e)}"
    
    return render_template("index.html", weather=weather, error=error, city=city)

@app.route("/api/weather/<city>")
def api_weather(city):
    try:
        weather = get_weather(city)
        if weather:
            return jsonify(weather)
        return jsonify({"error": "City not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)