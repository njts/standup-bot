from datetime import date
from unittest import mock

import openai

from standup.models import StandupUpdate
from standup.summarize import summarize
from tests.helpers import completion

SETTINGS = {"model": "gpt-3.5-turbo", "temperature": 0.2, "max_tokens": 500}
UPDATES = [
    StandupUpdate(
        chat_id=1, user="Ana", day=date(2023, 5, 2), yesterday="fixed the login", today="tests", blockers="API keys"
    ),
]


def test_asks_the_model_for_a_summary():
    with mock.patch("openai.ChatCompletion.create", return_value=completion(" Done: Ana fixed the login. ")) as create:
        text = summarize(UPDATES, SETTINGS)

    assert text == "Done: Ana fixed the login."
    kwargs = create.call_args.kwargs
    assert kwargs["model"] == "gpt-3.5-turbo"
    assert kwargs["max_tokens"] == 500
    assert kwargs["messages"][0]["role"] == "system"
    assert kwargs["messages"][1] == {
        "role": "user",
        "content": "Ana: yesterday: fixed the login; today: tests; blockers: API keys",
    }


def test_no_updates_means_no_request():
    with mock.patch("openai.ChatCompletion.create") as create:
        assert summarize([], SETTINGS) == "No stand-up updates yet today."
    create.assert_not_called()


def test_a_rate_limit_is_reported_not_raised():
    with mock.patch("openai.ChatCompletion.create", side_effect=openai.error.RateLimitError("Rate limit reached")):
        text = summarize(UPDATES, SETTINGS)

    assert text == "The summary service is busy, try /summary again in a minute."
