# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A small Python job that posts a daily just-after-midnight Pacific Oakland weather summary (the predicted 8:30 AM temperature and chance of rain, the 5 PM chance of rain, and an umbrella hint) to a Discord webhook. It runs on GitHub Actions; there is no server or long-running process.

## Commands

Run everything from the repo root (a local virtualenv lives in `.venv/`):

```sh
pip install -r requirements.txt
python -m src.main                                   # real run: hits WeatherAPI and posts to Discord
pytest                                               # all tests (in testing/)
pytest testing/test_weather_notifier.py::test_get_forecast_at_hour   # single test
gh workflow run weather.yml                          # trigger the Actions job manually
```

`python -m src.main` reads `WEATHERAPI_API_KEY` and `DISCORD_WEBHOOK_URL` from `.env` (see `.env.example`); `WEATHERAPI_URL` optionally overrides the API endpoint. There is no linter or formatter configured.

## Architecture

- `src/main.py` is the entry point: load config → fetch → build message → send. On any exception it posts a `⚠️ weather notifier failed` message to Discord (with the API key scrubbed, since `requests` errors include the query URL) and then re-raises so the Actions run fails.
- `src/weather_notifier.py` holds the WeatherAPI (`forecast.json`) client plus pure functions that turn the JSON into the message text. WeatherAPI is hourly, so 8:30 AM is estimated from the `08:00` and `09:00` hours (average temp, higher chance of rain); the evening line is the `17:00` hour. The umbrella hint fires when either chance of rain is at least `UMBRELLA_THRESHOLD` (40%) or the 8:00, 9:00 or 17:00 condition text contains "rain".
- `src/discord_notifier.py` is a single `send_discord_message` that POSTs `{"content": ...}` to the webhook.
- Imports are package-qualified (`from src.x import ...`), so the code must be run as a module from the repo root (`python -m src.main`), not as `python src/main.py`.

## Tests

Tests live in `testing/` (the empty `tests/` dir is untracked and unused). They make no network calls: message-building tests use a synthetic WeatherAPI payload from `make_data()`, and the Discord test monkeypatches `requests.post`. The workflow runs `pytest` before sending, so a failing test blocks that morning's message.

## Scheduling (`.github/workflows/weather.yml`)

A single cron runs at 08:07 UTC (12:07 AM PST, 1:07 AM PDT). GitHub cron is UTC-only and doesn't follow DST. It must stay after local midnight so the run uses the right day's forecast. GitHub often starts scheduled runs hours late; since the message is a forecast for the day, that only matters if a run slips past 8:30 AM. `workflow_dispatch` allows manual runs. Secrets `WEATHERAPI_API_KEY` and `DISCORD_WEBHOOK_URL` must be set as repo Actions secrets.
