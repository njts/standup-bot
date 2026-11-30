from datetime import date
from typing import Optional

from pydantic import BaseModel, validator

NO_BLOCKERS = {"", "-", "no", "none", "nothing", "n/a"}


class StandupUpdate(BaseModel):
    chat_id: int
    user: str
    day: date
    yesterday: str
    today: str
    blockers: Optional[str] = None

    class Config:
        orm_mode = True

    @validator("user", "yesterday", "today")
    def not_blank(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("must not be empty")
        return value

    @validator("blockers")
    def no_blockers_is_none(cls, value):
        if value is None or value.strip().lower() in NO_BLOCKERS:
            return None
        return value.strip()

    @classmethod
    def from_message(cls, chat_id: int, user: str, day: date, text: str) -> "StandupUpdate":
        """Reads 'yesterday | today | blockers', the text after /standup."""
        parts = [part.strip() for part in text.split("|")]
        if len(parts) < 2:
            raise ValueError("write /standup what you did | what you will do | blockers")
        return cls(
            chat_id=chat_id,
            user=user,
            day=day,
            yesterday=parts[0],
            today=parts[1],
            blockers=parts[2] if len(parts) > 2 else None,
        )
