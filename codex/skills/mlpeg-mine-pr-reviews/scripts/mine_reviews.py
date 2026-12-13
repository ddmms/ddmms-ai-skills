#!/usr/bin/env python3
"""Collect read-only evidence from merged ML-PEG benchmark pull requests."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

STAGE_PATTERNS = {
    "calc": re.compile(r"^ml_peg/calcs/[^/]+/[^/]+/calc_[^/]+\.py$"),
    "analysis": re.compile(r"^ml_peg/analysis/[^/]+/[^/]+/analyse_[^/]+\.py$"),
    "metrics": re.compile(r"^ml_peg/analysis/[^/]+/[^/]+/metrics\.yml$"),
    "app": re.compile(r"^ml_peg/app/[^/]+/[^/]+/app_[^/]+\.py$"),
    "docs": re.compile(r"^docs/source/(?:user_guide/)?benchmarks/.+\.rst$"),
}

TOPIC_PATTERNS = {
    "explicit_precision": re.compile(
        r"\bprecision\b|default_dtype|float(?:32|64)|double precision", re.IGNORECASE
    ),
    "integer_charge_spin": re.compile(
        r"integer charge|integer spin|charge(?:s)?\b|spin(?:s)?\b|multiplicit",
        re.IGNORECASE,
    ),
    "failure_missing_data": re.compile(
        r"\bfail(?:ed|ure|ing)?\b|exception|\bnan\b|\bnone\b|missing data|explode",
        re.IGNORECASE,
    ),
    "external_inputs": re.compile(
        r"\bs3\b|download|upload|input data|reference data|credentials|archive|zip",
        re.IGNORECASE,
    ),
    "raw_outputs_pipeline": re.compile(
        r"trajectory|\btraj\b|raw output|calculation output|analysis machine|cache",
        re.IGNORECASE,
    ),
    "metrics_scoring": re.compile(
        r"metric|score|normalis|normaliz|weight|aggregation|threshold|higher is",
        re.IGNORECASE,
    ),
    "app_interactivity": re.compile(
        r"callback|dropdown|tab(?:s)?\b|click|visuali[sz]|plotly|app\b", re.IGNORECASE
    ),
    "runtime_markers": re.compile(
        r"runtime|speed|slow|very.slow|pytest.mark|mock calculation", re.IGNORECASE
    ),
    "dispersion": re.compile(r"\bd3\b|dispersion|functional|\bpbe\b", re.IGNORECASE),
    "element_filtering": re.compile(
        r"element(?:s|al)?\b|composition|compatible|coverage", re.IGNORECASE
    ),
    "reproducibility": re.compile(
        r"random|seed|reproduc|determin|machine-dependent|platform", re.IGNORECASE
    ),
}

THREAD_QUERY = """
query($owner:String!, $name:String!, $number:Int!) {
  repository(owner:$owner, name:$name) {
    pullRequest(number:$number) {
      reviewThreads(first:100) {
        totalCount
        nodes {
          isResolved
          isOutdated
          comments(first:1) { nodes { databaseId } }
        }
      }
    }
  }
}
"""


def gh_json(arguments: list[str]) -> Any:
    """Run a read-only GitHub CLI request and decode its JSON response."""
    command = ["gh", "api", *arguments]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip()
        raise RuntimeError(f"GitHub request failed: {' '.join(command)}\n{detail}")
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(
            f"GitHub returned invalid JSON for {' '.join(command)}"
        ) from exc


def rest_pages(endpoint: str, *, limit: int | None = None) -> list[dict[str, Any]]:
    """Fetch REST list pages without mutating GitHub state."""
    records: list[dict[str, Any]] = []
    page = 1
    while limit is None or len(records) < limit:
        payload = gh_json(
            [endpoint, "--method", "GET", "-f", "per_page=100", "-f", f"page={page}"]
        )
        if not isinstance(payload, list):
            raise TypeError(f"Expected a list response from {endpoint}")
        records.extend(payload)
        if len(payload) < 100:
            break
        page += 1
    return records[:limit] if limit is not None else records


def parse_date(value: str) -> datetime:
    """Parse an ISO timestamp or YYYY-MM-DD date as UTC."""
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed.astimezone(UTC)


def list_merged_pulls(
    repo: str, candidate_limit: int, since: datetime | None
) -> list[dict[str, Any]]:
    """Return recent merged pull requests, newest merge first."""
    pulls = rest_pages(
        f"repos/{repo}/pulls?state=closed&sort=updated&direction=desc",
        limit=candidate_limit,
    )
    merged = [pull for pull in pulls if pull.get("merged_at")]
    if since is not None:
        merged = [pull for pull in merged if parse_date(pull["merged_at"]) >= since]
    return sorted(merged, key=lambda pull: pull["merged_at"], reverse=True)


def benchmark_stages(files: list[dict[str, Any]]) -> set[str]:
    """Identify benchmark pipeline stages touched by a pull request."""
    return {
        stage
        for stage, pattern in STAGE_PATTERNS.items()
        if any(pattern.search(file["filename"]) for file in files)
    }


def is_new_benchmark(
    files: list[dict[str, Any]], *, include_extensions: bool, min_stages: int
) -> bool:
    """Test whether a changed-file set represents a benchmark contribution."""
    stages = benchmark_stages(files)
    calc_files = [
        file for file in files if STAGE_PATTERNS["calc"].search(file["filename"])
    ]
    if not calc_files or len(stages) < min_stages:
        return False
    if include_extensions:
        return True
    return any(file.get("status") == "added" for file in calc_files)


def thread_status(repo: str, number: int) -> tuple[dict[int, dict[str, bool]], bool]:
    """Map top-level inline comment IDs to review-thread state."""
    owner, name = repo.split("/", maxsplit=1)
    payload = gh_json(
        [
            "graphql",
            "-f",
            f"query={THREAD_QUERY}",
            "-f",
            f"owner={owner}",
            "-f",
            f"name={name}",
            "-F",
            f"number={number}",
        ]
    )
    threads = payload["data"]["repository"]["pullRequest"]["reviewThreads"]
    states: dict[int, dict[str, bool]] = {}
    for thread in threads["nodes"]:
        nodes = thread["comments"]["nodes"]
        if nodes and nodes[0].get("databaseId") is not None:
            states[int(nodes[0]["databaseId"])] = {
                "resolved": bool(thread["isResolved"]),
                "outdated": bool(thread["isOutdated"]),
            }
    return states, threads["totalCount"] > len(threads["nodes"])


def is_human_reviewer(comment: dict[str, Any], pr_author: str) -> bool:
    """Exclude author replies and bot-authored comments."""
    user = comment.get("user") or {}
    login = str(user.get("login") or "")
    return bool(
        login
        and login.casefold() != pr_author.casefold()
        and user.get("type") != "Bot"
        and not login.casefold().endswith("[bot]")
    )


def topic_names(body: str) -> list[str]:
    """Return discovery-topic names matching a comment body."""
    return [name for name, pattern in TOPIC_PATTERNS.items() if pattern.search(body)]


def collect_comments(
    repo: str, pull: dict[str, Any]
) -> tuple[list[dict[str, Any]], list[str]]:
    """Collect substantive human review feedback for one pull request."""
    number = int(pull["number"])
    author = pull["user"]["login"]
    states, truncated = thread_status(repo, number)
    warnings = []
    if truncated:
        warnings.append(
            f"PR #{number} has more than 100 review threads. Status is partial"
        )

    comments: list[dict[str, Any]] = []

    sources = {
        "inline": f"pulls/{number}/comments",
        "review": f"pulls/{number}/reviews",
        "discussion": f"issues/{number}/comments",
    }
    for kind, path in sources.items():
        for item in rest_pages(f"repos/{repo}/{path}"):
            body = (item.get("body") or "").strip()
            if not body or not is_human_reviewer(item, author):
                continue
            if kind == "inline" and item.get("in_reply_to_id") is not None:
                continue
            state = states.get(int(item["id"]), {}) if kind == "inline" else {}
            comments.append(
                {
                    "id": f"{kind}-{item['id']}",
                    "kind": kind,
                    "author": item["user"]["login"],
                    "body": body,
                    "path": item.get("path"),
                    "line": item.get("line") or item.get("original_line"),
                    "created_at": item.get("submitted_at") or item.get("created_at"),
                    "url": item.get("html_url"),
                    "resolved": state.get("resolved"),
                    "outdated": state.get("outdated"),
                    "topics": topic_names(body),
                }
            )

    return sorted(comments, key=lambda item: item["created_at"] or ""), warnings


def summarize_topics(pulls: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Summarize topic evidence by distinct PR and author."""
    evidence: dict[str, dict[str, Any]] = defaultdict(
        lambda: {
            "comment_count": 0,
            "pulls": set(),
            "authors": set(),
            "comment_ids": [],
        }
    )
    for pull in pulls:
        for comment in pull["comments"]:
            for topic in comment["topics"]:
                evidence[topic]["comment_count"] += 1
                evidence[topic]["pulls"].add(pull["number"])
                evidence[topic]["authors"].add(pull["author"])
                evidence[topic]["comment_ids"].append(comment["id"])
    output = {}
    for topic in TOPIC_PATTERNS:
        item = evidence[topic]
        output[topic] = {
            "comment_count": item["comment_count"],
            "pull_count": len(item["pulls"]),
            "contributor_count": len(item["authors"]),
            "pulls": sorted(item["pulls"]),
            "comment_ids": item["comment_ids"],
        }
    return output


def compact_text(value: str, limit: int = 220) -> str:
    """Collapse Markdown to a short, table-safe excerpt."""
    text = re.sub(r"\s+", " ", value).strip().replace("|", "\\|")
    return text if len(text) <= limit else f"{text[: limit - 1]}…"


def render_markdown(corpus: dict[str, Any]) -> str:
    """Render a compact evidence digest for the sampled PRs."""
    summary = corpus["summary"]
    lines = [
        "# ML-PEG PR review mining digest",
        "",
        f"Generated: {corpus['generated_at']}",
        "",
        (
            f"Merged benchmark PRs sampled: {summary['pull_count']}. "
            f"Contributors: {summary['contributor_count']}. "
            f"Human review comments: {summary['comment_count']}."
        ),
        "",
        "## Seed-topic counts",
        "",
        "| Topic | PRs | Contributors | Comments |",
        "|---|---:|---:|---:|",
    ]
    for topic, item in corpus["topics"].items():
        lines.append(
            f"| `{topic}` | {item['pull_count']} | "
            f"{item['contributor_count']} | {item['comment_count']} |"
        )

    lines.extend(["", "## Sampled pull requests", ""])
    for pull in corpus["pull_requests"]:
        stages = ", ".join(pull["stages"])
        lines.append(
            f"- [#{pull['number']} {pull['title']}]({pull['url']}) — "
            f"@{pull['author']}, {pull['merged_at'][:10]}, {stages}"
        )

    lines.extend(["", "## Representative matched comments", ""])
    for topic in TOPIC_PATTERNS:
        representatives = []
        represented_pulls: set[int] = set()
        for pull in corpus["pull_requests"]:
            if pull["number"] in represented_pulls:
                continue
            match = next(
                (comment for comment in pull["comments"] if topic in comment["topics"]),
                None,
            )
            if match:
                representatives.append((pull, match))
                represented_pulls.add(pull["number"])
            if len(representatives) == 3:
                break
        if not representatives:
            continue
        lines.extend([f"### {topic}", ""])
        for pull, comment in representatives:
            lines.append(
                f"- [PR #{pull['number']} comment]({comment['url']}) by "
                f"@{comment['author']}: {compact_text(comment['body'])}"
            )
        lines.append("")

    if corpus["warnings"]:
        lines.extend(["## Warnings", ""])
        lines.extend(f"- {warning}" for warning in corpus["warnings"])
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def parse_args() -> argparse.Namespace:
    """Parse command-line options."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo", default="ddmms/ml-peg", help="GitHub owner/repository"
    )
    parser.add_argument("--sample-size", type=int, default=30)
    parser.add_argument("--candidate-limit", type=int, default=250)
    parser.add_argument(
        "--min-stages",
        type=int,
        default=3,
        help="Minimum distinct calc/analysis/metrics/app/docs stages",
    )
    parser.add_argument("--since", help="Only consider PRs merged on/after YYYY-MM-DD")
    parser.add_argument(
        "--include-extensions",
        action="store_true",
        help="Include benchmark PRs without a newly added calc file",
    )
    parser.add_argument(
        "--exclude-author",
        action="append",
        default=[],
        help="PR author to exclude (repeatable)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        required=True,
    )
    parser.add_argument("--markdown", type=Path, help="Optional Markdown digest path")
    return parser.parse_args()


def main() -> int:
    """Collect, summarize, and save the review corpus."""
    args = parse_args()
    if shutil.which("gh") is None:
        print("error: GitHub CLI (`gh`) is required", file=sys.stderr)
        return 1
    if args.sample_size < 1 or args.candidate_limit < 1 or args.min_stages < 1:
        print(
            "error: sample size, candidate limit, and min stages must be positive",
            file=sys.stderr,
        )
        return 2

    try:
        since = parse_date(args.since) if args.since else None
    except ValueError:
        print("error: expected --since YYYY-MM-DD", file=sys.stderr)
        return 2
    excluded = {author.casefold() for author in args.exclude_author}

    try:
        merged = list_merged_pulls(args.repo, args.candidate_limit, since)
        by_author: dict[str, dict[str, Any]] = {}
        for pull in merged:
            user = pull.get("user") or {}
            author = user.get("login")
            if not author or user.get("type") == "Bot" or author.endswith("[bot]"):
                continue
            author_key = author.casefold()
            if author_key in excluded:
                continue
            files = rest_pages(f"repos/{args.repo}/pulls/{pull['number']}/files")
            if not is_new_benchmark(
                files,
                include_extensions=args.include_extensions,
                min_stages=args.min_stages,
            ):
                continue
            stages = benchmark_stages(files)
            score = 1000 * len(stages) + sum(
                int(file.get("changes") or 0) for file in files
            )
            candidate = {"pull": pull, "files": files, "stages": stages, "score": score}
            if author_key not in by_author or score > by_author[author_key]["score"]:
                by_author[author_key] = candidate

        selected = sorted(
            by_author.values(),
            key=lambda item: (item["pull"]["merged_at"], item["score"]),
            reverse=True,
        )[: args.sample_size]

        warnings = []
        if len(selected) < args.sample_size:
            warnings.append(
                f"Requested {args.sample_size} contributors but found {len(selected)} "
                f"within {len(merged)} merged candidates"
            )

        pull_records = []
        for item in selected:
            pull = item["pull"]
            comments, pull_warnings = collect_comments(args.repo, pull)
            warnings.extend(pull_warnings)
            pull_records.append(
                {
                    "number": int(pull["number"]),
                    "title": pull["title"],
                    "url": pull["html_url"],
                    "author": pull["user"]["login"],
                    "merged_at": pull["merged_at"],
                    "stages": sorted(item["stages"]),
                    "files": [
                        {
                            "path": file["filename"],
                            "status": file.get("status"),
                            "changes": file.get("changes"),
                        }
                        for file in item["files"]
                    ],
                    "comments": comments,
                }
            )
    except (KeyError, RuntimeError, TypeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    topics = summarize_topics(pull_records)
    corpus = {
        "generated_at": datetime.now(UTC).isoformat(),
        "repo": args.repo,
        "selection": {
            "sample_size": args.sample_size,
            "candidate_limit": args.candidate_limit,
            "min_stages": args.min_stages,
            "since": args.since,
            "include_extensions": args.include_extensions,
            "excluded_authors": sorted(excluded),
            "method": (
                "highest-scoring qualifying benchmark PR per distinct contributor"
            ),
        },
        "summary": {
            "pull_count": len(pull_records),
            "contributor_count": len(
                {pull["author"].casefold() for pull in pull_records}
            ),
            "comment_count": sum(len(pull["comments"]) for pull in pull_records),
        },
        "warnings": warnings,
        "topics": topics,
        "pull_requests": pull_records,
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(corpus, indent=2) + "\n", encoding="utf-8")
    if args.markdown:
        args.markdown.parent.mkdir(parents=True, exist_ok=True)
        args.markdown.write_text(render_markdown(corpus), encoding="utf-8")

    print(
        f"Wrote {len(pull_records)} PRs and "
        f"{corpus['summary']['comment_count']} comments "
        f"to {args.output}"
    )
    if args.markdown:
        print(f"Wrote Markdown digest to {args.markdown}")
    for warning in warnings:
        print(f"warning: {warning}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
