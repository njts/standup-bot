# Standup Bot

A Telegram bot for daily stand-ups. Everyone in the team chat sends `/standup what I did | what I do today | blockers`; `/summary` asks the OpenAI API for a short summary of the day, replies with it and posts it to a Slack channel. Updates are stored with SQLAlchemy (SQLite by default) and settings live in `config.yaml`.

It reads `TELEGRAM_BOT_TOKEN`, `OPENAI_API_KEY`, and optionally `SLACK_WEBHOOK_URL` and `DATABASE_URL` from the environment (see `.env.example`).

To run it (Python 3.8): `pip install -r requirements.txt`, set the variables, then `python -m standup.bot`. Or build the Dockerfile.

To run the tests: `pip install -r requirements-dev.txt` and then `pytest`. Telegram, OpenAI and Slack are mocked, so the tests need no network and no keys. CI runs the same commands on pull requests.
