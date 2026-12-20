import pytest

from sentinel.models import Finding


def test_fingerprint_is_stable_and_ignores_evidence():
    a = Finding("mcp_watcher", "npm:x@1", "poisoned desc", "high", evidence="a")
    b = Finding("mcp_watcher", "npm:x@1", "poisoned desc", "high", evidence="b")
    assert a.fingerprint == b.fingerprint
    assert len(a.fingerprint) == 64


def test_rejects_bad_severity():
    with pytest.raises(ValueError):
        Finding("s", "t", "x", "urgent")


def test_to_dict_has_fingerprint():
    d = Finding("s", "t", "x", "low").to_dict()
    assert {"source", "target", "title", "severity", "evidence", "ts", "fingerprint"} <= d.keys()
