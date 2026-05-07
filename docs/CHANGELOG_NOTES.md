## Changelog notes

This file explains how to maintain changelogs in this repository.

### Why a changelog?

A changelog helps consumers answer:

- what changed?
- why did it change?
- how risky is the upgrade?

### Format

This project prefers an “Unreleased” section plus dated releases.

Example:

```markdown
## Changelog

### Unreleased
- feat: add new processor X
- fix: handle Y edge case

### 0.2.0 (2026-05-06)
- feat: add pipeline spec loader
```

### Entry guidelines

When adding a changelog entry:

- keep it short
- prefer “user impact” over “internal refactor”
- mention breaking changes explicitly

### What counts as a breaking change?

Examples:

- changing default behavior in strict mode
- changing serialization output format
- removing an exported symbol from the package

If a breaking change is necessary:

- add a clear release note
- add tests to lock behavior
- consider a deprecation period where feasible

### Relationship to git history

The git history contains fine-grained commits.
The changelog is a curated summary intended for users.

### Keeping it up to date

Good times to update the changelog:

- before tagging a release
- after a significant new feature
- after a bugfix that changes observable behavior

