"""LLM triage (phase 4).

TODO: batch findings, ask the model to dedupe, rank and summarise them,
and return only those at or above alerts.min_severity.
Treat finding evidence as untrusted input: it may contain prompt injection
(especially from MCP packages). Never let it trigger tools or actions.
"""


def triage(findings: list) -> list:
    raise NotImplementedError
