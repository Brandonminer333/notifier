# notifier

Sends a daily Oakland weather forecast to Discord just after midnight (Pacific). The message has the predicted 8:30 AM temperature and chance of rain, the 5 PM chance of rain, and a ☔ reminder when rain looks likely. It runs on GitHub Actions (`.github/workflows/weather.yml`).

## Setup

1. **Discord webhook:** In your Discord server, go to Channel → Edit Channel → Integrations → Webhooks → New Webhook, then copy the webhook URL.
2. **WeatherAPI key:** Get a free key from https://www.weatherapi.com.
3. **Repo secrets:** In GitHub, go to Settings → Secrets and variables → Actions. Add:
   - `DISCORD_WEBHOOK_URL`
   - `WEATHERAPI_API_KEY`
4. **Test it:** Go to Actions → Morning weather → Run workflow, or run `gh workflow run weather.yml`.

## Local run

```sh
pip install -r requirements.txt
cat > .env <<'ENV'
WEATHERAPI_API_KEY=...
DISCORD_WEBHOOK_URL=...
ENV
python -m src.main
pytest
```

## Notes

- The workflow is scheduled for 08:07 UTC, which is 12:07 AM PST (1:07 AM PDT; GitHub cron runs in UTC and ignores daylight saving). It must run after local midnight so it picks up the right day's forecast.
- WeatherAPI forecasts whole hours, so 8:30 AM is estimated from 8:00 and 9:00: the average temperature and the higher chance of rain.
- The umbrella reminder appears when either chance of rain is 40% or more, or when the 8:00, 9:00 or 5 PM forecast mentions rain.
- GitHub often starts scheduled runs several hours late. Because the message is a forecast for the day, that only matters if a run slips past 8:30 AM.
- GitHub disables schedules on public repos after 60 days with no activity; re-enable it from the Actions tab.
