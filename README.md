# fournil-sandbox

[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/therealm-tech/fournil-sandbox/badge)](https://scorecard.dev/viewer/?uri=github.com/therealm-tech/fournil-sandbox)

A small command-line tool that serves as the sample project of
[fournil](https://github.com/therealm-tech/fournil)'s end-to-end tests.

## Description

`fournil-sandbox` greets people, turns titles into URL slugs and counts words.
It calls no network service and is meant to be cheap to build and test, so that
coding agents can change it over and over. It is not a library to depend on.

## The need

An end-to-end test of a software factory needs a repository it can really
change: one where a ticket fits in a few lines, the tests fail when the code
breaks, and a CI run takes little time. Using a real project for that means
slow runs and unwanted changes. This one exists to be changed.

## Getting started

### Prerequisites

[mise](https://mise.jdx.dev/installing-mise.html), which installs every other
tool, on macOS and Linux.

### Installation

```bash
git clone https://github.com/therealm-tech/fournil-sandbox.git
```

```bash
cd fournil-sandbox
```

```bash
mise trust
```

```bash
mise install
```

```bash
task setup
```

### Configuration

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `FOURNIL_SANDBOX_SHOUT` | no | `false` | Greet in capitals, like `greet --shout` |

### Usage

```bash
uv run fournil-sandbox greet Ada
```

```bash
uv run fournil-sandbox slug "Hello World"
```

```bash
uv run fournil-sandbox count "one two three"
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Apache-2.0 — see [LICENSE](LICENSE).
