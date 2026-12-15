# dev-cli-docgen

Introspects `argparse` (and duck-typed click) CLIs to auto-generate synchronized Markdown usage docs. Written in Python for developer tooling, ASTs, code generators, and linters, it runs locally and its test suite is fully testable offline.

## Problem

Help text in code and README usage tables drift apart. This generator reads the live parser object — options, defaults, choices, required flags — so docs can never lag the CLI.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Generate docs for a module:

```bash
dev-cli-docgen mytool.py --output CLI.md
```

3. Or print to stdout:

```bash
dev-cli-docgen mytool.py
```

## Architecture

The target module is loaded and `build_parser()` (or a module-level parser/click command) is introspected. Each action becomes a table row with flags, metavar, choices, default, and required marker. Modules must expose `build_parser()` for argparse.

## Usage

```python
from dev_cli_docgen import document_module

md = document_module("mytool.py")
print(md)
```

CLI flags: positional `source`, and `--output/-o`.

## License

Apache-2.0. See [LICENSE](LICENSE).
