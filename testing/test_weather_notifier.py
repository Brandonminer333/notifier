import pytest

from src.weather_notifier import (
    build_weather_message,
    get_forecast_at_hour,
    get_morning_forecast,
    is_rain_expected,
)


def make_data(evening_rain=10, evening_condition="Sunny", morning_rain=(5, 15)):
    hours = [
        {
            "time": f"2026-12-12 {h:02d}:00",
            "temp_f": 40 + h,
            "condition": {"text": "Partly cloudy"},
            "chance_of_rain": 5,
        }
        for h in range(24)
    ]
    hours[8]["chance_of_rain"], hours[9]["chance_of_rain"] = morning_rain
    hours[17].update(temp_f=58.4, chance_of_rain=evening_rain,
                     condition={"text": evening_condition})
    return {
        # The job runs just after midnight, so localtime is early in the day.
        "location": {"localtime": "2026-12-12 0:09"},
        "forecast": {"forecastday": [{"date": "2026-12-12", "hour": hours}]},
    }


def test_is_rain_expected():
    assert is_rain_expected("Light rain shower")
    assert is_rain_expected("Heavy RAIN")
    assert not is_rain_expected("Sunny")


def test_get_forecast_at_hour():
    assert get_forecast_at_hour(make_data(), 17)["temp_f"] == 58.4


def test_get_forecast_at_hour_missing():
    data = make_data()
    data["forecast"]["forecastday"][0]["hour"].pop()  # drop 23:00
    with pytest.raises(ValueError):
        get_forecast_at_hour(data, 23)


def test_get_morning_forecast_interpolates():
    morning = get_morning_forecast(make_data(morning_rain=(20, 35)))
    assert morning["temp_f"] == 48.5  # between 48 (8:00) and 49 (9:00)
    assert morning["chance_of_rain"] == 35  # the higher of the two hours


def test_build_weather_message_no_umbrella():
    msg = build_weather_message(make_data(evening_rain=39))
    assert "Sat Dec 12" in msg
    assert "8:30 AM: 48°F · 15% rain" in msg
    assert "5 PM: 39% rain" in msg
    assert "umbrella" not in msg


def test_build_weather_message_umbrella_by_evening_chance():
    assert "umbrella" in build_weather_message(make_data(evening_rain=40))


def test_build_weather_message_umbrella_by_morning_chance():
    assert "umbrella" in build_weather_message(make_data(morning_rain=(0, 40)))


def test_build_weather_message_umbrella_by_condition():
    msg = build_weather_message(make_data(evening_rain=0, evening_condition="Patchy rain nearby"))
    assert "umbrella" in msg
