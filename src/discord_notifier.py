import os

import requests


def send_discord_message(content: str, webhook_url: str | None = None) -> None:
    """Post a message to a Discord channel webhook."""
    webhook_url = webhook_url or os.getenv("DISCORD_WEBHOOK_URL")
    if not webhook_url:
        raise ValueError("Missing DISCORD_WEBHOOK_URL in environment.")
    response = requests.post(webhook_url, json={"content": content}, timeout=10)
    response.raise_for_status()
