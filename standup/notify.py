import requests


def post_to_slack(webhook_url: str, team: str, summary: str) -> bool:
    """Posts the summary to a Slack incoming webhook, if one is configured."""
    if not webhook_url:
        return False
    response = requests.post(webhook_url, json={"text": "*{} stand-up*\n{}".format(team, summary)}, timeout=10)
    response.raise_for_status()
    return True
