#!/usr/bin/env python3
"""Synchronize pack-mm skills metadata and CLI reference from upstream ddmms/pack-mm."""

from __future__ import annotations

import argparse
import ast
import json
from pathlib import Path
import subprocess
import tempfile
import tomllib
import urllib.request

UPSTREAM_REPO = "https://github.com/ddmms/pack-mm.git"
UPSTREAM_DOCS = "https://ddmms.github.io/pack-mm/"
GROUP_ROOT = Path(__file__).resolve().parent.parent


def check_docs_reachable() -> bool:
    """Return True if the official pack-mm docs site responds with HTTP 200."""
    try:
        req = urllib.request.Request(UPSTREAM_DOCS, method="HEAD")
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status == 200
    except Exception:
        return False


def read_version(repo: Path) -> str:
    """Read project version from pyproject.toml."""
    data = tomllib.loads((repo / "pyproject.toml").read_text(encoding="utf-8"))
    return str(data["project"]["version"])


def parse_cli_options(cli_path: Path) -> tuple[dict[str, list[str]], list[dict[str, str]]]:
    """Parse Enum choices and Typer Option definitions from pack_mm/cli/packmm.py."""
    tree = ast.parse(cli_path.read_text(encoding="utf-8"))
    enums: dict[str, list[str]] = {}
    options: list[dict[str, str]] = []

    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            values: list[str] = []
            for item in node.body:
                if (
                    isinstance(item, ast.Assign)
                    and isinstance(item.value, ast.Constant)
                    and isinstance(item.value.value, str)
                ):
                    values.append(item.value.value)
            if values:
                enums[node.name] = values

        if isinstance(node, ast.FunctionDef) and node.name == "packmm":
            args = node.args.args
            defaults = node.args.defaults
            offset = len(args) - len(defaults)
            for idx, arg in enumerate(args):
                default_node = defaults[idx - offset] if idx >= offset else None
                flag = "--" + arg.arg.replace("_", "-")
                type_str = ast.unparse(arg.annotation) if arg.annotation else "Any"
                default_val = ""
                help_text = ""
                if isinstance(default_node, ast.Call):
                    if default_node.args:
                        default_val = ast.unparse(default_node.args[0])
                    for kw in default_node.keywords:
                        if kw.arg == "help" and isinstance(kw.value, ast.Constant):
                            help_text = " ".join(str(kw.value.value).split())
                options.append(
                    {
                        "flag": flag,
                        "type": type_str,
                        "default": default_val,
                        "help": help_text,
                    }
                )
    return enums, options


def render_cli_options(
    version: str,
    enums: dict[str, list[str]],
    options: list[dict[str, str]],
) -> str:
    """Render references/cli_options.md."""
    lines = [
        f"# `packmm` CLI Options Reference (v{version})",
        "",
        "Entry point: `packmm` (`pack_mm.cli.packmm:app`). Also accepts `--config <file.yaml>` via `typer-config`.",
        "",
        "## Enum Choices",
        "",
    ]
    for name, vals in enums.items():
        formatted = ", ".join(f"`{v}`" for v in vals)
        lines.append(f"- **`{name}`**: {formatted}")

    lines.extend(
        [
            "",
            "## Options",
            "",
            "| Flag | Type | Default | Description |",
            "| :--- | :--- | :--- | :--- |",
        ]
    )
    for opt in options:
        desc = opt["help"].replace("|", "\\|")
        lines.append(
            f"| `{opt['flag']}` | `{opt['type']}` | `{opt['default']}` | {desc} |"
        )
    lines.append("")
    return "\n".join(lines)


def write_or_check(path: Path, content: str, check: bool) -> bool:
    """Write content if changed, or report drift in --check mode."""
    existing = path.read_text(encoding="utf-8") if path.exists() else None
    if existing == content:
        return False
    if check:
        print(f"[OUT OF DATE] {path.relative_to(GROUP_ROOT)}")
        return True
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"[UPDATED] {path.relative_to(GROUP_ROOT)}")
    return True


def sync(repo: Path, check: bool) -> int:
    """Run synchronization against a pack-mm checkout."""
    version = read_version(repo)
    enums, options = parse_cli_options(repo / "pack_mm" / "cli" / "packmm.py")

    changed = False
    changed |= write_or_check(GROUP_ROOT / "VERSION", f"{version}\n", check)

    plugin_path = GROUP_ROOT / "plugin.json"
    plugin = json.loads(plugin_path.read_text(encoding="utf-8"))
    plugin["version"] = version
    changed |= write_or_check(
        plugin_path, json.dumps(plugin, indent=2) + "\n", check
    )

    changed |= write_or_check(
        GROUP_ROOT / "skills" / "pack-mm-core" / "references" / "cli_options.md",
        render_cli_options(version, enums, options),
        check,
    )

    if not changed:
        print(f"pack-mm skills are up to date (v{version}).")
    return 1 if (check and changed) else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Update pack-mm skills from upstream.")
    parser.add_argument(
        "--check", action="store_true", help="Check for drift without modifying files."
    )
    parser.add_argument(
        "--repo", type=Path, default=None, help="Path to a local ddmms/pack-mm checkout."
    )
    args = parser.parse_args()

    if args.repo is not None:
        return sync(args.repo.resolve(), args.check)

    docs_ok = check_docs_reachable()
    print(
        f"Upstream docs ({UPSTREAM_DOCS}): {'reachable' if docs_ok else 'unreachable (offline?)'}"
    )

    with tempfile.TemporaryDirectory(prefix="pack-mm-sync-") as tmp:
        clone_dir = Path(tmp) / "pack-mm"
        subprocess.run(
            ["git", "clone", "--depth", "1", UPSTREAM_REPO, str(clone_dir)],
            check=True,
        )
        return sync(clone_dir, args.check)


if __name__ == "__main__":
    raise SystemExit(main())
