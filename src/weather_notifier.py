from datetime import datetime, timedelta
from dotenv import load_dotenv
import requests
import os

DEFAULT_WEATHERAPI_URL = "https://api.weatherapi.com/v1/forecast.json"
UMBRELLA_THRESHOLD = 40  # percent chance of rain


def load_weather_api_config():
    """Load API URL and key from environment variables."""
    load_dotenv()
    url = os.getenv('WEATHERAPI_URL') or DEFAULT_WEATHERAPI_URL
    api_key = os.getenv('WEATHERAPI_API_KEY')
    if not api_key:
        raise ValueError("Missing WEATHERAPI_API_KEY in environment.")
    return url, api_key


def fetch_weather_data(url: str, api_key: str, location: str = "Oakland, CA", days: int = 1) -> dict:
    """Fetch forecast data from WeatherAPI."""
    params = {
        "key": api_key,
        "q": location,
        "days": days,
        "aqi": "no",
        "alerts": "no",
    }
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def get_closest_forecast_hour(data: dict, hours_ahead: int = 0) -> dict:
    """Find the forecast hour closest to now + `hours_ahead`."""
    hours = data["forecast"]["forecastday"][0]["hour"]
    local_time = datetime.strptime(data["location"]["localtime"], "%Y-%m-%d %H:%M")
    target_time = local_time + timedelta(hours=hours_ahead)

    return min(hours, key=lambda h: abs(
        datetime.strptime(h["time"], "%Y-%m-%d %H:%M") - target_time
    ))


def get_forecast_at_hour(data: dict, hour: int) -> dict:
    """Return today's forecast entry for the given hour (0-23)."""
    suffix = f"{hour:02d}:00"
    for h in data["forecast"]["forecastday"][0]["hour"]:
        if h["time"].endswith(suffix):
            return h
    raise ValueError(f"No forecast found for {suffix}")


def is_rain_expected(condition: str) -> bool:
    """Return True if the condition suggests rain."""
    return "rain" in condition.lower()


def build_weather_message(data: dict, location_name: str = "Oakland") -> str:
    """Build the Discord message: current conditions plus the 5 PM forecast."""
    current = data["current"]
    now_hour = get_closest_forecast_hour(data)
    evening = get_forecast_at_hour(data, 17)
    date = datetime.strptime(data["location"]["localtime"], "%Y-%m-%d %H:%M")

    evening_rain = int(evening["chance_of_rain"])
    evening_condition = evening["condition"]["text"]
    umbrella = evening_rain >= UMBRELLA_THRESHOLD or is_rain_expected(evening_condition)

    lines = [
        f"**{location_name} weather – {date:%a %b} {date.day}**",
        f"Now: {round(current['temp_f'])}°F, {current['condition']['text']} · "
        f"{int(now_hour['chance_of_rain'])}% rain",
        f"5 PM: {round(evening['temp_f'])}°F, {evening_condition} · {evening_rain}% rain"
        + ("  ☔ bring an umbrella" if umbrella else ""),
    ]
    return "\n".join(lines)
