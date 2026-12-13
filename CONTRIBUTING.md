# Contributing

Bug reports and feature requests go to the [issue tracker](https://github.com/therealm-tech/fournil-sandbox/issues); a
vulnerability goes through [SECURITY.md](SECURITY.md) instead.

## Development setup

Install [mise](https://mise.jdx.dev/installing-mise.html), which installs the
tools [`mise.toml`](mise.toml) lists. Then, from a fresh clone:

```bash
mise trust
```

```bash
mise install
```

```bash
task setup
```

`task --list` shows every command.

## Running the tests

The whole suite:

```bash
task test
```

A subset:

```bash
task test -- -k slugify
```

The tests need no service and no network once the dependencies are installed.
Those of `scripts/release.sh` work on throwaway Git repositories.

`task coverage` measures line and branch coverage and writes its HTML report to
`htmlcov/`.

Every change comes with tests, written as given / when / then: the test's name
says all three, and its body is split accordingly.

## Pre-commit hooks

`task setup` installs them; they must pass before a push. The list is in
[`.pre-commit-config.yaml`](.pre-commit-config.yaml).

```bash
task lint
```

```bash
pre-commit run ruff-check --all-files
```

Fix what a hook reports rather than skipping it: CI runs the same hooks.

## Continuous integration

| Workflow | Purpose | Reproduce locally |
| --- | --- | --- |
| [`quality.yaml`](.github/workflows/quality.yaml) | lint and tests | `task lint`, `task test` |
| [`coverage.yaml`](.github/workflows/coverage.yaml) | coverage report | `task coverage` |
| [`security.yaml`](.github/workflows/security.yaml) | vulnerability scan, also daily | `trivy fs .` |
| [`scorecard.yaml`](.github/workflows/scorecard.yaml) | OpenSSF Scorecard | — |

The `pre-commit`, `test` and `trivy fs` checks are required to merge. No
workflow needs a secret.

## Submitting a change

Work on a branch, with a lowercase, imperative commit subject. Open a pull request. It
merges by squash, once the required checks pass, with its documentation and
tests in the same change.

## Releasing

A maintainer releases from an up-to-date default branch:

```bash
task release -- app --minor
```

The script bumps the version, commits, tags `vX.Y.Z` and asks before pushing.
`--dry-run` shows what it would do.
