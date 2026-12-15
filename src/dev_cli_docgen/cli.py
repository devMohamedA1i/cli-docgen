"""CLI for dev-cli-docgen."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .core import document_module


def build_parser():
    p = argparse.ArgumentParser(
        prog="dev-cli-docgen", description="Generate Markdown docs for a Python CLI module."
    )
    p.add_argument(
        "source", type=Path, help="module with build_parser() returning an argparse parser"
    )
    p.add_argument("--output", "-o", type=Path)
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        markdown = document_module(args.source)
        if args.output:
            args.output.write_text(markdown, encoding="utf-8")
            print(f"wrote docs to {args.output}")
        else:
            sys.stdout.write(markdown)
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
