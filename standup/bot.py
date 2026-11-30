"""Telegram bot that collects daily stand-ups and writes the summary."""
import logging
import os
from datetime import date

import openai
from telegram import Update
from telegram.ext import CallbackContext, CommandHandler, Updater

from .config import load_config
from .models import StandupUpdate
from .notify import post_to_slack
from .store import StandupStore
from .summarize import summarize

logger = logging.getLogger(__name__)

HELP = (
    "Send your stand-up as:\n"
    "/standup what you did yesterday | what you do today | blockers\n\n"
    "/summary writes today's summary for the team.\n"
    "/count shows how many stand-ups this chat has stored."
)


def start(update: Update, context: CallbackContext) -> None:
    update.message.reply_text("Hi! I collect the team's daily stand-ups.\n\n" + HELP)


def standup(update: Update, context: CallbackContext) -> None:
    store = context.bot_data["store"]
    user = update.effective_user
    try:
        entry = StandupUpdate.from_message(
            chat_id=update.effective_chat.id,
            user=user.first_name or user.username,
            day=date.today(),
            text=" ".join(context.args),
        )
    except ValueError as err:
        update.message.reply_text("Could not read that: {}".format(err))
        return

    store.save(entry)
    update.message.reply_text("Thanks {}, noted for {}.".format(entry.user, entry.day.isoformat()))


def summary(update: Update, context: CallbackContext) -> None:
    config = context.bot_data["config"]
    store = context.bot_data["store"]

    updates = store.for_day(update.effective_chat.id, date.today())
    text = summarize(updates, config["summary"])
    update.message.reply_text(text)

    if updates:
        try:
            post_to_slack(context.bot_data.get("slack_webhook_url"), config["team"], text)
        except Exception:  # Slack being down must not break the bot.
            logger.exception("could not post the summary to Slack")


def count(update: Update, context: CallbackContext) -> None:
    store = context.bot_data["store"]
    update.message.reply_text("Stand-ups stored for this chat: {}".format(store.count(update.effective_chat.id)))


def build_updater(token: str, store: StandupStore, config: dict, slack_webhook_url: str = None) -> Updater:
    updater = Updater(token, use_context=True)
    dispatcher = updater.dispatcher
    dispatcher.bot_data.update({"store": store, "config": config, "slack_webhook_url": slack_webhook_url})

    dispatcher.add_handler(CommandHandler("start", start))
    dispatcher.add_handler(CommandHandler("help", start))
    dispatcher.add_handler(CommandHandler("standup", standup))
    dispatcher.add_handler(CommandHandler("summary", summary))
    dispatcher.add_handler(CommandHandler("count", count))
    return updater


def main() -> None:
    logging.basicConfig(format="%(asctime)s %(name)s %(levelname)s %(message)s", level=logging.INFO)
    config = load_config()
    openai.api_key = os.environ["OPENAI_API_KEY"]

    store = StandupStore(config["database"]["url"])
    removed = store.purge_older_than(config.get("retention_days", 90), date.today())
    logger.info("removed %d old stand-ups", removed)

    updater = build_updater(os.environ["TELEGRAM_BOT_TOKEN"], store, config, os.environ.get("SLACK_WEBHOOK_URL"))
    updater.start_polling()
    updater.idle()


if __name__ == "__main__":
    main()
