from typing import Any, Dict, List

import openai

from .models import StandupUpdate

SYSTEM_PROMPT = (
    "You write short daily stand-up summaries for a software team. "
    "Group the updates under Done, Next and Blockers, name the people, "
    "and keep it under 150 words."
)


def format_updates(updates: List[StandupUpdate]) -> str:
    return "\n".join(
        "{}: yesterday: {}; today: {}; blockers: {}".format(u.user, u.yesterday, u.today, u.blockers or "none")
        for u in updates
    )


def summarize(updates: List[StandupUpdate], settings: Dict[str, Any]) -> str:
    if not updates:
        return "No stand-up updates yet today."

    try:
        response = openai.ChatCompletion.create(
            model=settings.get("model", "gpt-3.5-turbo"),
            temperature=settings.get("temperature", 0.2),
            max_tokens=settings.get("max_tokens", 500),
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": format_updates(updates)},
            ],
        )
    except openai.error.RateLimitError:
        return "The summary service is busy, try /summary again in a minute."

    return response["choices"][0]["message"]["content"].strip()
