from datetime import datetime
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


def get_morning_forecast(data: dict) -> dict:
    """Estimate 8:30 AM from the 8:00 and 9:00 hourly entries.

    WeatherAPI only gives whole hours, so the temperature is the average of the two
    and the chance of rain is the higher of the two.
    """
    eight = get_forecast_at_hour(data, 8)
    nine = get_forecast_at_hour(data, 9)
    return {
        "temp_f": (eight["temp_f"] + nine["temp_f"]) / 2,
        "chance_of_rain": max(int(eight["chance_of_rain"]), int(nine["chance_of_rain"])),
        "conditions": [eight["condition"]["text"], nine["condition"]["text"]],
    }


def build_weather_message(data: dict, location_name: str = "Oakland") -> str:
    """Build the Discord message: 8:30 AM temp and rain chance, plus the 5 PM rain chance."""
    morning = get_morning_forecast(data)
    evening = get_forecast_at_hour(data, 17)
    date = datetime.strptime(data["forecast"]["forecastday"][0]["date"], "%Y-%m-%d")

    morning_rain = morning["chance_of_rain"]
    evening_rain = int(evening["chance_of_rain"])
    conditions = morning["conditions"] + [evening["condition"]["text"]]
    umbrella = (max(morning_rain, evening_rain) >= UMBRELLA_THRESHOLD
                or any(is_rain_expected(c) for c in conditions))

    lines = [
        f"**{location_name} weather – {date:%a %b} {date.day}**",
        f"8:30 AM: {round(morning['temp_f'])}°F · {morning_rain}% rain",
        f"5 PM: {evening_rain}% rain",
    ]
    if umbrella:
        lines.append("☔ bring an umbrella")
    return "\n".join(lines)
