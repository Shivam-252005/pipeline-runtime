# Error budget (security pipeline)

This document defines practical error budget targets for the security log pipeline.

## Definitions

- **Parse success rate**: fraction of input syslog lines that successfully parse into `SyslogEvent`.
- **Normalization success rate**: fraction of parsed events that normalize into a classified event (`class_name != "unknown"`).
- **Redaction correctness**: fraction of events where sensitive fields are removed/redacted as policy requires.

## Targets

These targets are realistic for heterogeneous environments:

- **Parse success rate**: >= 99.5% (rolling 24h)
- **Normalization success rate**: >= 95% (rolling 24h)
- **Unknown event share**: <= 5% (rolling 24h)
- **Redaction correctness**: 100% for mandatory fields (auth tokens, passwords, Authorization headers)

## Alerting thresholds

- Parse success < 99% over 15 minutes → warn (format drift likely)
- Parse success < 97% over 15 minutes → page (pipeline health impact)
- Unknown share > 10% over 1h → warn (coverage gap)

## Operational notes

- “Unknown” is not automatically “bad” — it may represent new event shapes.
- Treat “unknown” spikes as a signal to add fixtures + update classifiers.

