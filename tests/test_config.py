from standup.config import load_config


def test_reads_the_config_file(config):
    assert config["team"] == "Platform team"
    assert config["summary"]["model"] == "gpt-3.5-turbo"
    assert config["database"]["url"] == "sqlite:///standups.db"
    assert config["retention_days"] == 90


def test_database_url_from_the_environment(tmp_path, monkeypatch):
    path = tmp_path / "config.yaml"
    path.write_text("team: Ops\nsummary:\n  model: gpt-4\ndatabase:\n  url: sqlite:///local.db\n")
    monkeypatch.setenv("DATABASE_URL", "postgresql://db.internal/standups")

    config = load_config(str(path))

    assert config["team"] == "Ops"
    assert config["summary"] == {"model": "gpt-4"}
    assert config["database"]["url"] == "postgresql://db.internal/standups"
