from sentinel import cli


def test_alert_test_dry_run(capsys):
    assert cli.main(["alert-test", "--dry-run"]) == 0
    assert "Alert pipeline is working" in capsys.readouterr().out


def test_alert_test_without_secrets_fails(monkeypatch, capsys):
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.delenv("TELEGRAM_CHAT_ID", raising=False)
    assert cli.main(["alert-test"]) == 1
    assert "must be set" in capsys.readouterr().err
