# src/main.py
from dotenv import load_dotenv

from src.discord_notifier import send_discord_message
from src.weather_notifier import (
    build_weather_message,
    fetch_weather_data,
    load_weather_api_config,
)

LOCATION = "Oakland, CA"


def main():
    """Fetch Oakland weather and post it to Discord."""
    load_dotenv()
    api_key = None
    try:
        url, api_key = load_weather_api_config()
        data = fetch_weather_data(url=url, api_key=api_key, location=LOCATION)
        message = build_weather_message(data)
        print(message)
        send_discord_message(message)
    except Exception as e:
        try:
            error = str(e)
            if api_key:
                error = error.replace(api_key, "***")  # requests errors include the URL
            send_discord_message(f"⚠️ weather notifier failed: {error}")
        except Exception as notify_error:
            print("Could not send failure notice:", notify_error)
        raise


if __name__ == "__main__":
    main()
