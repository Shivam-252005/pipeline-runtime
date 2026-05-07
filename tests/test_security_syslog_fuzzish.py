from __future__ import annotations

import random
import string

import pytest

from pipeline_runtime.integrations.security_logs.syslog import SyslogParseError, parse_rfc3164


def _rand_word(n: int) -> str:
    return "".join(random.choice(string.ascii_letters) for _ in range(n))


def test_syslog_parser_rejects_garbage_deterministically() -> None:
    # Property-like check: random strings should not crash the parser
    # (it should raise SyslogParseError).
    random.seed(1337)
    for _ in range(200):
        s = _rand_word(random.randint(5, 80))
        with pytest.raises(SyslogParseError):
            _ = parse_rfc3164(s)


def test_syslog_parser_accepts_valid_prefixes() -> None:
    # Construct a minimally valid RFC3164-ish line and ensure no crash.
    line = "May  7 01:23:45 host app[1]: hello"
    ev = parse_rfc3164(line)
    assert ev.host == "host"
    assert ev.app == "app"

