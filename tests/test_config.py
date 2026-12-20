import pytest

from sentinel import config


def test_loads_example(monkeypatch, tmp_path):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "tok")
    p = tmp_path / "s.yaml"
    p.write_text("alerts:\n  min_severity: high\n")
    s = config.load(p)
    assert s.min_severity == "high"
    assert s.secrets.telegram_bot_token == "tok"


def test_rejects_bad_threshold(tmp_path):
    p = tmp_path / "s.yaml"
    p.write_text("alerts:\n  min_severity: nope\n")
    with pytest.raises(ValueError):
        config.load(p)


def test_missing_file_gives_defaults(tmp_path):
    assert config.load(tmp_path / "absent.yaml").min_severity == "medium"


@pytest.mark.parametrize(
    ("sev", "thr", "ok"),
    [("high", "medium", True), ("low", "medium", False), ("medium", "medium", True)],
)
def test_at_or_above(sev, thr, ok):
    assert config.at_or_above(sev, thr) is ok
