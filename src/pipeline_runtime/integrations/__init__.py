from __future__ import annotations

"""Integration modules.

Integrations are adapters around the core pipeline runtime for real-world inputs
and outputs (e.g. syslog ingestion, cloud audit logs, SIEM forwarding).

They are designed to be:
- deterministic
- dependency-free (stdlib only)
- safe by default (no network calls unless explicitly invoked)
"""

