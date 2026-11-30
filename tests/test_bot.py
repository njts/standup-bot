from datetime import date
from types import SimpleNamespace
from unittest import mock

from standup import bot
from standup.models import StandupUpdate
from tests.helpers import completion


def make_update(first_name="Ana", chat_id=42):
    update = mock.MagicMock()
    update.effective_chat.id = chat_id
    update.effective_user.first_name = first_name
    update.effective_user.username = first_name.lower()
    return update


def make_context(store, config, text="", slack_webhook_url=None):
    return SimpleNamespace(
        bot_data={"store": store, "config": config, "slack_webhook_url": slack_webhook_url},
        args=text.split(),
    )


def test_start_explains_the_commands(store, config):
    update = make_update()
    bot.start(update, make_context(store, config))
    assert "/standup" in update.message.reply_text.call_args.args[0]


def test_standup_saves_the_update(store, config):
    update = make_update()

    bot.standup(update, make_context(store, config, "fixed the login | write tests | none"))

    entries = store.for_day(42, date.today())
    assert [(e.user, e.yesterday, e.today, e.blockers) for e in entries] == [
        ("Ana", "fixed the login", "write tests", None)
    ]
    assert update.message.reply_text.call_args.args[0].startswith("Thanks Ana, noted for ")


def test_standup_explains_the_format(store, config):
    update = make_update()

    bot.standup(update, make_context(store, config, "just some words"))

    assert store.count(42) == 0
    assert update.message.reply_text.call_args.args[0].startswith("Could not read that:")


def test_summary_replies_and_posts_to_slack(store, config):
    store.save(StandupUpdate(chat_id=42, user="Ana", day=date.today(), yesterday="a", today="b"))
    update = make_update()
    context = make_context(store, config, slack_webhook_url="https://example.com/slack-hook")

    with mock.patch("openai.ChatCompletion.create", return_value=completion("Ana did a, next b.")), mock.patch(
        "standup.notify.requests.post"
    ) as post:
        bot.summary(update, context)

    update.message.reply_text.assert_called_once_with("Ana did a, next b.")
    post.assert_called_once_with(
        "https://example.com/slack-hook",
        json={"text": "*Platform team stand-up*\nAna did a, next b."},
        timeout=10,
    )


def test_summary_without_updates_skips_slack(store, config):
    update = make_update()

    with mock.patch("standup.notify.requests.post") as post:
        bot.summary(update, make_context(store, config, slack_webhook_url="https://example.com/slack-hook"))

    update.message.reply_text.assert_called_once_with("No stand-up updates yet today.")
    post.assert_not_called()


def test_count(store, config):
    store.save(StandupUpdate(chat_id=42, user="Ana", day=date.today(), yesterday="a", today="b"))
    update = make_update()

    bot.count(update, make_context(store, config))

    update.message.reply_text.assert_called_once_with("Stand-ups stored for this chat: 1")


def test_build_updater_registers_the_commands(store, config):
    with mock.patch("standup.bot.Updater") as updater_class:
        updater = bot.build_updater("123456:TEST-TOKEN", store, config)

    updater_class.assert_called_once_with("123456:TEST-TOKEN", use_context=True)
    handlers = [call.args[0] for call in updater.dispatcher.add_handler.call_args_list]
    assert [h.command for h in handlers] == [["start"], ["help"], ["standup"], ["summary"], ["count"]]
