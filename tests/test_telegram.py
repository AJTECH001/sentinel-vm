import io
import json

import pytest

from sentinel.alerts import telegram
from sentinel.config import Secrets
from sentinel.models import Finding

SECRETS = Secrets("123:abc", "42", None)


class FakeResp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_format_escapes_untrusted_html():
    f = Finding("mcp_watcher", "<script>", "<b>evil</b>", "critical", evidence="<a href=x>")
    out = telegram.format_finding(f)
    assert "<script>" not in out and "&lt;script&gt;" in out
    assert "&lt;a href=x&gt;" in out
    assert out.startswith("🔴")


def test_format_truncates():
    f = Finding("s", "t", "x" * 5000, "low")
    assert len(telegram.format_finding(f)) <= telegram.MAX_LEN


def test_send_requires_secrets():
    with pytest.raises(telegram.AlertError):
        telegram.send("hi", Secrets(None, None, None))


def test_send_posts_payload(monkeypatch):
    seen = {}

    def fake_urlopen(req, timeout):
        seen["url"] = req.full_url
        seen["body"] = json.loads(req.data)
        return FakeResp(b'{"ok": true}')

    monkeypatch.setattr(telegram.urllib.request, "urlopen", fake_urlopen)
    telegram.send("hello", SECRETS)
    assert seen["url"].endswith("/bot123:abc/sendMessage")
    assert seen["body"] == {
        "chat_id": "42",
        "text": "hello",
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }


def test_send_api_error(monkeypatch):
    monkeypatch.setattr(
        telegram.urllib.request,
        "urlopen",
        lambda req, timeout: FakeResp(b'{"ok": false, "description": "chat not found"}'),
    )
    with pytest.raises(telegram.AlertError, match="chat not found"):
        telegram.send("x", SECRETS)


def test_network_error_does_not_leak_token(monkeypatch):
    def boom(req, timeout):
        raise OSError(f"failed {req.full_url}")

    monkeypatch.setattr(telegram.urllib.request, "urlopen", boom)
    with pytest.raises(telegram.AlertError) as ei:
        telegram.send("x", SECRETS)
    assert "123:abc" not in str(ei.value)
