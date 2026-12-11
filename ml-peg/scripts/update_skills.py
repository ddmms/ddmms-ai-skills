#!/usr/bin/env python3
"""Synchronize ml-peg skills metadata and reference catalogs from upstream ddmms/ml-peg."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import subprocess
import tempfile
import tomllib
import urllib.request

UPSTREAM_REPO = "https://github.com/ddmms/ml-peg.git"
UPSTREAM_DOCS = "https://ddmms.github.io/ml-peg/"
GROUP_ROOT = Path(__file__).resolve().parent.parent


def check_docs_reachable() -> bool:
    """Return True if the official ML-PEG docs site responds with HTTP 200."""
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


def collect_benchmarks(repo: Path) -> dict[str, list[str]]:
    """Discover all categories and benchmarks under ml_peg/calcs."""
    calcs_root = repo / "ml_peg" / "calcs"
    cats: dict[str, list[str]] = {}
    for calc_file in sorted(calcs_root.glob("*/*/calc_*.py")):
        cat = calc_file.parent.parent.name
        bench = calc_file.parent.name
        if calc_file.name == f"calc_{bench}.py":
            cats.setdefault(cat, []).append(bench)
    return {k: sorted(set(v)) for k, v in sorted(cats.items())}


def parse_models_yml(models_path: Path) -> dict[str, dict[str, str]]:
    """Parse top-level entries from models.yml without requiring PyYAML."""
    try:
        import yaml  # type: ignore[import-untyped]

        raw = yaml.safe_load(models_path.read_text(encoding="utf-8")) or {}
        parsed: dict[str, dict[str, str]] = {}
        for name, cfg in raw.items():
            if not isinstance(cfg, dict):
                continue
            parsed[str(name)] = {
                "class_name": str(cfg.get("class_name", "")),
                "module": str(cfg.get("module", "")),
                "level_of_theory": str(cfg.get("level_of_theory", "")),
                "trained_on_dispersion": str(cfg.get("trained_on_dispersion", "")),
            }
        return parsed
    except Exception:
        pass

    parsed = {}
    current: str | None = None
    for line in models_path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line.startswith(" "):
            m = re.match(r"^([^:\s][^:]*):\s*$", line)
            if m:
                current = m.group(1).strip()
                parsed[current] = {
                    "class_name": "",
                    "module": "",
                    "level_of_theory": "",
                    "trained_on_dispersion": "",
                }
        elif current is not None and line.startswith("  ") and not line.startswith("    "):
            m = re.match(r"^\s{2}(class_name|module|level_of_theory|trained_on_dispersion):\s*(.+)$", line)
            if m:
                val = m.group(2).split("#", 1)[0].strip().strip("\"'")
                parsed[current][m.group(1)] = val
    return parsed


def render_benchmarks_catalog(version: str, cats: dict[str, list[str]]) -> str:
    """Render references/benchmarks_catalog.md."""
    total = sum(len(v) for v in cats.values())
    lines = [
        f"# ML-PEG Benchmarks Catalog (v{version})",
        "",
        f"Total: **{total} benchmarks** across **{len(cats)} categories** (discovered from `ml_peg/calcs/<category>/<benchmark>/calc_<benchmark>.py`).",
        "",
        "| Category | Count | Benchmarks |",
        "| :--- | :---: | :--- |",
    ]
    for cat, benches in cats.items():
        bench_list = ", ".join(f"`{b}`" for b in benches)
        lines.append(f"| `{cat}` | {len(benches)} | {bench_list} |")
    lines.append("")
    return "\n".join(lines)


def render_models_registry(version: str, models: dict[str, dict[str, str]]) -> str:
    """Render references/models_registry.md."""
    by_class: dict[str, list[tuple[str, dict[str, str]]]] = {}
    for name, cfg in models.items():
        by_class.setdefault(cfg.get("class_name") or "unknown", []).append((name, cfg))

    lines = [
        f"# ML-PEG Models Registry (v{version})",
        "",
        f"Total: **{len(models)} registered models** across **{len(by_class)} calculator classes** in `ml_peg/models/models.yml`.",
        "",
        "| Calculator Class | Module | Count | Models (Level of Theory) |",
        "| :--- | :--- | :---: | :--- |",
    ]
    for cls in sorted(by_class):
        entries = by_class[cls]
        module = entries[0][1].get("module", "")
        summary = ", ".join(
            f"`{n}` ({c.get('level_of_theory', '?')})" for n, c in entries
        )
        lines.append(f"| `{cls}` | `{module}` | {len(entries)} | {summary} |")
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
    """Run synchronization against an ml-peg checkout."""
    version = read_version(repo)
    cats = collect_benchmarks(repo)
    models = parse_models_yml(repo / "ml_peg" / "models" / "models.yml")

    changed = False
    changed |= write_or_check(GROUP_ROOT / "VERSION", f"{version}\n", check)

    plugin_path = GROUP_ROOT / "plugin.json"
    plugin = json.loads(plugin_path.read_text(encoding="utf-8"))
    plugin["version"] = version
    changed |= write_or_check(
        plugin_path, json.dumps(plugin, indent=2) + "\n", check
    )

    changed |= write_or_check(
        GROUP_ROOT / "skills" / "ml-peg-core" / "references" / "benchmarks_catalog.md",
        render_benchmarks_catalog(version, cats),
        check,
    )
    changed |= write_or_check(
        GROUP_ROOT / "skills" / "ml-peg-models" / "references" / "models_registry.md",
        render_models_registry(version, models),
        check,
    )

    if not changed:
        print(f"ml-peg skills are up to date (v{version}).")
    return 1 if (check and changed) else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Update ml-peg skills from upstream.")
    parser.add_argument("--check", action="store_true", help="Check for drift without modifying files.")
    parser.add_argument("--repo", type=Path, default=None, help="Path to a local ddmms/ml-peg checkout.")
    args = parser.parse_args()

    if args.repo is not None:
        return sync(args.repo.resolve(), args.check)

    docs_ok = check_docs_reachable()
    print(f"Upstream docs ({UPSTREAM_DOCS}): {'reachable' if docs_ok else 'unreachable (offline?)'}")

    with tempfile.TemporaryDirectory(prefix="ml-peg-sync-") as tmp:
        clone_dir = Path(tmp) / "ml-peg"
        subprocess.run(
            ["git", "clone", "--depth", "1", UPSTREAM_REPO, str(clone_dir)],
            check=True,
        )
        return sync(clone_dir, args.check)


if __name__ == "__main__":
    raise SystemExit(main())
