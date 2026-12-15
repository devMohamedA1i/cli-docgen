"""argparse/click CLI introspection into Markdown usage docs."""

from __future__ import annotations

import importlib.util
import sys


def load_module(path):
    spec = importlib.util.spec_from_file_location("docgen_target", str(path))
    if spec is None or spec.loader is None:
        raise ValueError(f"cannot load module from {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["docgen_target"] = module
    spec.loader.exec_module(module)
    return module


def _argparse_rows(parser):
    rows = []
    for action in parser._actions:
        if action.dest == "help":
            continue
        flags = ", ".join(action.option_strings) if action.option_strings else action.dest
        metavar = action.metavar or action.dest.upper()
        default = "" if action.default is None else str(action.default)
        choices = ""
        if getattr(action, "choices", None):
            choices = " {" + ", ".join(str(c) for c in action.choices) + "}"
        rows.append(
            {
                "name": flags,
                "metavar": metavar,
                "help": action.help or "",
                "default": default,
                "choices": choices,
                "required": bool(getattr(action, "required", False)),
            }
        )
    return rows


def _click_rows(command):
    rows = []
    for param in getattr(command, "params", []):
        opts = getattr(param, "opts", []) or getattr(param, "secondary_opts", [])
        rows.append(
            {
                "name": ", ".join(opts) or param.name,
                "metavar": getattr(param, "name", "").upper(),
                "help": getattr(param, "help", "") or "",
                "default": "" if getattr(param, "default", None) is None else str(param.default),
                "choices": "",
                "required": bool(getattr(param, "required", False)),
            }
        )
    return rows


def find_parser(module):
    for attr in ("build_parser", "create_parser", "get_parser", "main_parser"):
        fn = getattr(module, attr, None)
        if callable(fn):
            candidate = fn()
            if hasattr(candidate, "_actions"):
                return candidate, "argparse"
    for attr in dir(module):
        obj = getattr(module, attr)
        if hasattr(obj, "_actions") and hasattr(obj, "parse_args"):
            return obj, "argparse"
        if hasattr(obj, "params") and hasattr(obj, "name"):
            return obj, "click"
    raise ValueError("no argparse parser or click command found in module")


def document_parser(parser, kind, prog=None):
    if kind == "click":
        rows = _click_rows(parser)
        prog_name = prog or getattr(parser, "name", "cli")
    else:
        rows = _argparse_rows(parser)
        prog_name = prog or getattr(parser, "prog", "cli")
    description = getattr(parser, "description", "") or ""
    lines = [f"# `{prog_name}` CLI", ""]
    if description:
        lines.append(description)
        lines.append("")
    lines.append("## Options")
    lines.append("")
    lines.append("| Option | Argument | Default | Required | Description |")
    lines.append("|---|---|---|---|---|")
    for row in rows:
        help_text = str(row["help"]).replace("|", "\\|")
        lines.append(
            f"| `{row['name']}` | {row['metavar']}{row['choices']} | "
            f"{row['default']} | {'yes' if row['required'] else 'no'} | {help_text} |"
        )
    lines.append("")
    return "\n".join(lines)


def document_module(path):
    module = load_module(path)
    parser, kind = find_parser(module)
    return document_parser(parser, kind)
