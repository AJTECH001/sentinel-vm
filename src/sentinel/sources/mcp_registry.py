"""Read-only client for the public MCP registry (registry.modelcontextprotocol.io).

We read server *metadata* only -- name, title, description, version. We never
download, install, or run a server. The worst an attacker controls here is text
we hand to a linter, which is exactly what makes the watcher safe to run.
"""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from dataclasses import dataclass

DEFAULT_BASE_URL = "https://registry.modelcontextprotocol.io"
_OFFICIAL_META = "io.modelcontextprotocol.registry/official"


@dataclass(frozen=True)
class RegistryServer:
    name: str
    version: str
    title: str
    description: str
    status: str
    updated_at: str


class RegistryError(RuntimeError):
    pass


def _http_get_json(url: str, timeout: float) -> dict:
    req = urllib.request.Request(url, headers={"Accept": "application/json"})  # noqa: S310
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
            return json.loads(resp.read())
    except Exception as exc:
        raise RegistryError(f"{type(exc).__name__}: {exc}") from exc


def _parse(item: dict) -> RegistryServer | None:
    server = item.get("server") or {}
    name = server.get("name")
    if not name:
        return None
    meta = (item.get("_meta") or {}).get(_OFFICIAL_META) or {}
    return RegistryServer(
        name=str(name),
        version=str(server.get("version") or ""),
        title=str(server.get("title") or ""),
        description=str(server.get("description") or ""),
        status=str(meta.get("status") or ""),
        updated_at=str(meta.get("updatedAt") or meta.get("publishedAt") or ""),
    )


def search(
    query: str,
    *,
    base_url: str = DEFAULT_BASE_URL,
    limit: int = 50,
    timeout: float = 15.0,
    get_json=_http_get_json,
) -> list[RegistryServer]:
    """Return servers matching a search term. `get_json` is injectable for tests."""
    q = urllib.parse.urlencode({"search": query, "limit": limit})
    data = get_json(f"{base_url}/v0/servers?{q}", timeout)
    servers = data.get("servers") if isinstance(data, dict) else None
    out: list[RegistryServer] = []
    for item in servers or []:
        if isinstance(item, dict):
            parsed = _parse(item)
            if parsed is not None:
                out.append(parsed)
    return out
