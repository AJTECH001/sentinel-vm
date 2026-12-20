from sentinel import config, scan, state
from sentinel.alerts import telegram
from sentinel.models import Finding


def _finding(sev, target="t", title="x"):
    return Finding(source="w", target=target, title=title, severity=sev)


def _settings(min_sev="medium", rate=20):
    return config.Settings(min_severity=min_sev, rate_limit_per_hour=rate)


def test_only_new_above_threshold_are_sent(monkeypatch, tmp_path):
    findings = [_finding("low", "a"), _finding("medium", "b"), _finding("high", "c")]
    monkeypatch.setattr(scan, "gather", lambda s: findings)
    sp = tmp_path / "seen.txt"

    sent = []
    rc = scan.scan(_settings(), send=lambda f, sec: sent.append(f.target), state_path=sp)
    assert rc == 0
    assert set(sent) == {"b", "c"}  # low is below the medium threshold

    sent.clear()  # second run: everything already seen
    scan.scan(_settings(), send=lambda f, sec: sent.append(f.target), state_path=sp)
    assert sent == []


def test_rate_limit_caps_sends(monkeypatch, tmp_path):
    monkeypatch.setattr(scan, "gather", lambda s: [_finding("high", f"t{i}") for i in range(5)])
    sent = []
    scan.scan(
        _settings(rate=2), send=lambda f, sec: sent.append(f.target), state_path=tmp_path / "s.txt"
    )
    assert len(sent) == 2


def test_dry_run_sends_and_persists_nothing(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(scan, "gather", lambda s: [_finding("high", "z")])
    sp = tmp_path / "s.txt"
    sent = []
    scan.scan(_settings(), dry_run=True, send=lambda f, sec: sent.append(f), state_path=sp)
    assert sent == []
    assert not sp.exists()
    assert "dry-run" in capsys.readouterr().out


def test_delivery_failure_returns_1_and_leaves_unseen(monkeypatch, tmp_path):
    monkeypatch.setattr(scan, "gather", lambda s: [_finding("high", "z")])

    def boom(f, sec):
        raise telegram.AlertError("nope")

    sp = tmp_path / "s.txt"
    rc = scan.scan(_settings(), send=boom, state_path=sp)
    assert rc == 1
    assert state.load(sp) == set()  # unsent finding is retried next run


def test_disabled_watchers_yield_no_findings():
    assert scan.gather(config.Settings()) == []
