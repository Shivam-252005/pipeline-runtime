## Versioning

This repository uses simple semantic versioning principles:

- MAJOR: breaking changes
- MINOR: new features (backward compatible)
- PATCH: bug fixes

### What counts as breaking?

- changing strict-mode behavior
- changing CLI output format
- removing or renaming public symbols

### Tagging releases

The GitHub Actions release workflow triggers on tags matching `v*`.

Example:

```bash
git tag v0.2.0
git push origin v0.2.0
```

### Pre-releases

If you need pre-releases, use tags like:

- `v0.2.0rc1`
- `v0.2.0-beta1`

### Practical guidance

- keep releases small and frequent
- write changelog entries for user-visible changes
- keep tests green before tagging

