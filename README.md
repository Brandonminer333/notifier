# notifier

Sends a daily 7:00 AM (Pacific) Oakland weather update to Discord. The message has the current temperature and chance of rain, plus the 5 PM forecast. It runs on GitHub Actions (`.github/workflows/weather.yml`).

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

- GitHub cron runs in UTC, so the workflow is scheduled at both 13:53 and 14:53 UTC (a few minutes early, off the top of the hour, to absorb GitHub's scheduling delays). A gate step lets only the one that matches 7 AM Pacific (with the current daylight saving setting) run.
- Scheduled runs can be a few minutes late. GitHub also disables schedules on public repos after 60 days with no activity; re-enable it from the Actions tab.
