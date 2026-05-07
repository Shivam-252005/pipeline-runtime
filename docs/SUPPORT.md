## Support

This is a small toolkit and does not provide formal support guarantees.

### Reporting issues

When reporting an issue, include:

- the command you ran
- the config file (or a minimal reproduction)
- the payload (or a minimal reproduction)
- the full error message/traceback

### Debugging checklist

- validate config (`pipeline-runtime validate --config ...`)
- dump merged config (`pipeline-runtime dump-config --config ...`)
- run with `--report` to see stats

### Contributing fixes

See `CONTRIBUTING.md` for development setup, linting, and tests.

### Compatibility

The project targets Python 3.11+.

If you need broader compatibility, treat it as a downstream fork and run the full test suite
on your target Python versions.

### License

See `LICENSE` for license terms.

### Status

This toolkit is actively developed and aims to keep backward compatibility where practical.

Thank you for using it.

Feedback and patches are welcome.

End.


