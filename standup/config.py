"""Settings from config.yaml, with overrides from the environment."""
import os
from typing import Any, Dict, Optional

import yaml

DEFAULT_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config.yaml")


def load_config(path: Optional[str] = None) -> Dict[str, Any]:
    path = path or os.environ.get("STANDUP_CONFIG", DEFAULT_PATH)
    with open(path) as f:
        config = yaml.load(f, Loader=yaml.FullLoader)

    config.setdefault("team", "Team")
    config.setdefault("summary", {})
    config.setdefault("database", {"url": "sqlite:///standups.db"})
    if os.environ.get("DATABASE_URL"):
        config["database"]["url"] = os.environ["DATABASE_URL"]
    return config
