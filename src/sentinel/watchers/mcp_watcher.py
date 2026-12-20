"""MCP / agent package watcher (phase 2).

TODO:
  1. Poll new/updated MCP packages (npm, PyPI, MCP registry).
  2. Download the package metadata and source (never install or run it).
  3. Run mcp-desc-lint on the tool descriptions.
  4. Emit a Finding for each hit; skip fingerprints already seen (data/seen.txt).
"""


def run() -> list:
    raise NotImplementedError
