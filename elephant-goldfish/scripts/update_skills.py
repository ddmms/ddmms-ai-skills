#!/usr/bin/env python3
"""Synchronize elephant-goldfish skills from upstream ddmms/elephant-goldfish (branch ddmms)."""

from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import tempfile

UPSTREAM_REPO = "https://github.com/ddmms/elephant-goldfish.git"
UPSTREAM_BRANCH = "ddmms"
GROUP_ROOT = Path(__file__).resolve().parent.parent

SKILLS = (
    "eg-brainstorm",
    "eg-prd",
    "eg-fix-bug",
    "eg-new-feature",
    "eg-precommit-review",
)

REQUIRED_MARKERS: dict[str, tuple[str, ...]] = {
    "eg-new-feature": (
        "<<<COMPREHENSION_START>>>",
        "<<<COMPREHENSION_END>>>",
        "<<<DESIGN_START>>>",
        "<<<DESIGN_END>>>",
        "<<<READINESS_START>>>",
        "<<<READINESS_END>>>",
    ),
    "eg-precommit-review": (
        "<<<TEMPLATE_START>>>",
        "<<<TEMPLATE_END>>>",
    ),
}


def read_upstream_version(repo: Path) -> str:
    """Return '<branch>@<short-sha>' for the upstream git checkout."""
    try:
        sha = subprocess.check_output(
            ["git", "-C", str(repo), "rev-parse", "--short", "HEAD"],
            text=True,
        ).strip()
        return f"{UPSTREAM_BRANCH}@{sha}"
    except Exception:
        return UPSTREAM_BRANCH


def adapt_for_antigravity(content: str) -> str:
    """Adapt Gemini CLI tool names to native Antigravity tools while preserving all workflow markers."""
    replacements = [
        (
            '`invoke_agent` (`agent_name="generalist"`)',
            '`invoke_subagent` (`TypeName: "self"`, `Model: "inherit"`)',
        ),
        (
            '`invoke_agent` (agent_name="generalist")',
            '`invoke_subagent` (`TypeName: "self"`, `Model: "inherit"`)',
        ),
        (
            '`invoke_agent` (`agent_name="codebase_investigator"` or `"generalist"`)',
            '`invoke_subagent` (`TypeName: "research"` or `"self"`, `Model: "inherit"`)',
        ),
        (
            '`invoke_agent` (`agent_name="generalist"` or `"codebase_investigator"`)',
            '`invoke_subagent` (`TypeName: "self"` or `"research"`, `Model: "inherit"`)',
        ),
        (
            '- `agent_name: "generalist"`',
            '- `TypeName: "self"`, `Model: "inherit"`',
        ),
        (
            '`agent_name="generalist"`',
            '`TypeName: "self"`, `Model: "inherit"`',
        ),
        ("`invoke_agent`", "`invoke_subagent`"),
        ("`ask_user`", "`ask_question`"),
        ("`run_shell_command`", "`run_command`"),
        ("`google_web_search` or `web_fetch`", "`search_web`"),
        ("`replace`", "`edit_file`"),
    ]
    adapted = content
    for old, new in replacements:
        adapted = adapted.replace(old, new)
    return adapted.rstrip("\n") + "\n"


def validate_skill(skill_name: str, content: str) -> None:
    """Ensure YAML frontmatter and required prompt markers remain intact."""
    if not content.startswith("---\n") or f"name: {skill_name}\n" not in content:
        raise ValueError(f"{skill_name}: missing expected YAML frontmatter")
    for marker in REQUIRED_MARKERS.get(skill_name, ()):
        if marker not in content:
            raise ValueError(f"{skill_name}: missing required marker {marker}")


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
    """Run synchronization against an elephant-goldfish checkout."""
    commands_dir = repo / "gemini" / "commands"
    if not commands_dir.is_dir():
        raise FileNotFoundError(
            f"Expected upstream templates directory at {commands_dir}"
        )

    version = read_upstream_version(repo)
    changed = False
    changed |= write_or_check(GROUP_ROOT / "VERSION", f"{version}\n", check)

    for skill_name in SKILLS:
        src = commands_dir / f"{skill_name}.md"
        if not src.is_file():
            raise FileNotFoundError(f"Missing upstream skill template: {src}")
        adapted = adapt_for_antigravity(src.read_text(encoding="utf-8"))
        validate_skill(skill_name, adapted)
        dst = GROUP_ROOT / "skills" / skill_name / "SKILL.md"
        changed |= write_or_check(dst, adapted, check)

    if not changed:
        print(f"elephant-goldfish skills are up to date ({version}).")
    return 1 if (check and changed) else 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Update elephant-goldfish skills from upstream ddmms/elephant-goldfish."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check for drift without modifying files.",
    )
    parser.add_argument(
        "--repo",
        type=Path,
        default=None,
        help="Path to a local ddmms/elephant-goldfish checkout (branch ddmms).",
    )
    args = parser.parse_args()

    if args.repo is not None:
        return sync(args.repo.resolve(), args.check)

    with tempfile.TemporaryDirectory(prefix="elephant-goldfish-sync-") as tmp:
        clone_dir = Path(tmp) / "elephant-goldfish"
        subprocess.run(
            [
                "git",
                "clone",
                "--depth",
                "1",
                "-b",
                UPSTREAM_BRANCH,
                UPSTREAM_REPO,
                str(clone_dir),
            ],
            check=True,
        )
        return sync(clone_dir, args.check)


if __name__ == "__main__":
    raise SystemExit(main())
