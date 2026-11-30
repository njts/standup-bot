from datetime import date

import pytest
from pydantic import ValidationError

from standup.models import StandupUpdate

DAY = date(2023, 5, 2)


def test_reads_a_message():
    entry = StandupUpdate.from_message(42, "Ana", DAY, " fixed the login | write tests | none ")
    assert entry.dict() == {
        "chat_id": 42,
        "user": "Ana",
        "day": DAY,
        "yesterday": "fixed the login",
        "today": "write tests",
        "blockers": None,
    }


def test_keeps_real_blockers():
    entry = StandupUpdate.from_message(42, "Ana", DAY, "a | b | waiting for API keys")
    assert entry.blockers == "waiting for API keys"


def test_blockers_are_optional():
    assert StandupUpdate.from_message(42, "Ana", DAY, "a | b").blockers is None


@pytest.mark.parametrize("text", ["", "just one part", " | today"])
def test_rejects_incomplete_updates(text):
    with pytest.raises(ValueError):
        StandupUpdate.from_message(42, "Ana", DAY, text)


def test_blank_fields_fail_validation():
    with pytest.raises(ValidationError) as err:
        StandupUpdate(chat_id=1, user="Ana", day=DAY, yesterday="review", today="   ")
    assert "today" in str(err.value)
