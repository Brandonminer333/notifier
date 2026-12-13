import pytest

from src.weather_notifier import (
    build_weather_message,
    get_closest_forecast_hour,
    get_forecast_at_hour,
    is_rain_expected,
)


def make_data(evening_rain=10, evening_condition="Sunny"):
    hours = [
        {
            "time": f"2026-12-12 {h:02d}:00",
            "temp_f": 50 + h - 6,
            "condition": {"text": "Partly cloudy"},
            "chance_of_rain": 5,
        }
        for h in range(6, 19)
    ]
    hours[1]["chance_of_rain"] = 15  # 07:00
    evening = hours[17 - 6]
    evening.update(temp_f=58.4, chance_of_rain=evening_rain,
                   condition={"text": evening_condition})
    return {
        "location": {"localtime": "2026-12-12 7:02"},
        "current": {"temp_f": 51.6, "condition": {"text": "Partly cloudy"}},
        "forecast": {"forecastday": [{"hour": hours}]},
    }


def test_is_rain_expected():
    assert is_rain_expected("Light rain shower")
    assert is_rain_expected("Heavy RAIN")
    assert not is_rain_expected("Sunny")


def test_get_closest_forecast_hour():
    data = make_data()
    assert get_closest_forecast_hour(data)["time"] == "2026-12-12 07:00"
    assert get_closest_forecast_hour(data, hours_ahead=2)["time"] == "2026-12-12 09:00"


def test_get_forecast_at_hour():
    assert get_forecast_at_hour(make_data(), 17)["temp_f"] == 58.4


def test_get_forecast_at_hour_missing():
    with pytest.raises(ValueError):
        get_forecast_at_hour(make_data(), 23)


def test_build_weather_message_no_umbrella():
    msg = build_weather_message(make_data(evening_rain=39))
    assert "Sat Dec 12" in msg
    assert "Now: 52°F, Partly cloudy · 15% rain" in msg
    assert "5 PM: 58°F, Sunny · 39% rain" in msg
    assert "umbrella" not in msg


def test_build_weather_message_umbrella_by_chance():
    assert "umbrella" in build_weather_message(make_data(evening_rain=40))


def test_build_weather_message_umbrella_by_condition():
    msg = build_weather_message(make_data(evening_rain=0, evening_condition="Patchy rain nearby"))
    assert "umbrella" in msg
