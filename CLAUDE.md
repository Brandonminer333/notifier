# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A small Python job that posts a daily 7:00 AM Pacific Oakland weather summary (current temp/rain chance plus the 5 PM forecast, with an umbrella hint) to a Discord webhook. It runs on GitHub Actions; there is no server or long-running process.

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
- `src/weather_notifier.py` holds the WeatherAPI (`forecast.json`) client plus pure functions that turn the JSON into the message text. The "now" values come from the forecast hour closest to `location.localtime`; the evening line is the `17:00` hour. The umbrella hint fires when the 5 PM chance of rain is at least `UMBRELLA_THRESHOLD` (40%) or the condition text contains "rain".
- `src/discord_notifier.py` is a single `send_discord_message` that POSTs `{"content": ...}` to the webhook.
- Imports are package-qualified (`from src.x import ...`), so the code must be run as a module from the repo root (`python -m src.main`), not as `python src/main.py`.

## Tests

Tests live in `testing/` (the empty `tests/` dir is untracked and unused). They make no network calls: message-building tests use a synthetic WeatherAPI payload from `make_data()`, and the Discord test monkeypatches `requests.post`. The workflow runs `pytest` before sending, so a failing test blocks that morning's message.

## Scheduling (`.github/workflows/weather.yml`)

GitHub cron is UTC-only, so the workflow is scheduled at both 13:53 and 14:53 UTC (a few minutes early, off the top of the hour, to absorb GitHub's scheduling delays). A gate step compares `github.event.schedule` with the current `America/Los_Angeles` offset and lets only the run that lands on 7 AM local proceed. Manual `workflow_dispatch` runs skip the gate. Secrets `WEATHERAPI_API_KEY` and `DISCORD_WEBHOOK_URL` must be set as repo Actions secrets.
