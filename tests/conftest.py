import socket

import pytest

from standup.config import load_config
from standup.store import StandupStore


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def refuse(*args, **kwargs):
        raise RuntimeError("tests must not open network connections")

    monkeypatch.setattr(socket.socket, "connect", refuse)


@pytest.fixture
def store(tmp_path):
    return StandupStore("sqlite:///{}".format(tmp_path / "standups.db"))


@pytest.fixture
def config(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("STANDUP_CONFIG", raising=False)
    return load_config()

