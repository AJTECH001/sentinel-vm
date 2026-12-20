"""Attack-surface diff on authorised scopes (phase 3).

TODO:
  1. Load config/scopes.yaml; refuse to run on any target not listed there.
  2. subfinder -> httpx -> nuclei.
  3. Diff against the last snapshot in data/; emit Findings for anything new only.
"""


def run(settings) -> list:
    raise NotImplementedError
