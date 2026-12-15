from dev_cli_docgen import document_module
from dev_cli_docgen.cli import main

SOURCE = (
    "import argparse\n"
    "\n"
    "def build_parser():\n"
    "    p = argparse.ArgumentParser(prog='mytool', description='Does things.')\n"
    "    p.add_argument('--input', required=True, help='input file')\n"
    "    p.add_argument('--count', type=int, default=3, help='how many')\n"
    "    p.add_argument('--mode', choices=['fast', 'slow'], default='fast')\n"
    "    return p\n"
)


def test_documentation_table(tmp_path):
    target = tmp_path / "tool.py"
    target.write_text(SOURCE)
    md = document_module(target)
    assert "# `mytool` CLI" in md
    assert "| `--input` |" in md
    assert "| yes | input file |" in md
    assert "{fast, slow}" in md


def test_cli(tmp_path, capsys):
    target = tmp_path / "tool.py"
    target.write_text(SOURCE)
    assert main([str(target)]) == 0
    assert "Does things." in capsys.readouterr().out
