"""Offline checks for the ML-PEG review collector."""

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "skills/mlpeg-mine-pr-reviews/scripts/mine_reviews.py"
)
spec = importlib.util.spec_from_file_location("mine_reviews", SCRIPT)
collector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(collector)


class ReviewTests(unittest.TestCase):
    def test_select_one_benchmark_per_contributor(self):
        pulls = [
            {
                "number": n,
                "user": {"login": author},
                "title": "New test",
                "merged_at": "2026-01-01",
                "html_url": "https://example.org",
            }
            for n, author in enumerate(["Alice", "alice", "Bot[bot]", "Bob"], 1)
        ]
        files = [
            {"filename": "ml_peg/calcs/cat/example/calc_example.py", "status": "added"},
            {"filename": "ml_peg/analysis/cat/example/metrics.yml"},
            {"filename": "docs/source/user_guide/benchmarks/cat.rst"},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "sample.json"
            with (
                patch.object(
                    sys,
                    "argv",
                    [
                        "mine_reviews",
                        "--output",
                        str(output),
                        "--sample-size",
                        "1",
                        "--exclude-author",
                        "bob",
                    ],
                ),
                patch.object(collector.shutil, "which", return_value="gh"),
                patch.object(collector, "list_merged_pulls", return_value=pulls),
                patch.object(
                    collector,
                    "rest_pages",
                    side_effect=[
                        files,
                        [*files, {"filename": "ml_peg/app/cat/example/app_example.py"}],
                    ],
                ),
                patch.object(collector, "collect_comments", return_value=([], [])),
            ):
                self.assertEqual(collector.main(), 0)
            data = json.loads(output.read_text())
            self.assertEqual([pr["number"] for pr in data["pull_requests"]], [2])

    def test_filter_comments_and_count_distinct_contributors(self):
        human = {"id": 1, "user": {"login": "Reviewer"}, "body": "Check precision"}
        inline = [
            human,
            dict(human, id=2, in_reply_to_id=1),
            dict(human, id=3, user={"login": "Author"}),
            dict(human, id=4, user={"login": "automation", "type": "Bot"}),
        ]
        pull = {"number": 7, "user": {"login": "author"}}
        with (
            patch.object(
                collector, "thread_status", return_value=({1: {"resolved": True}}, True)
            ),
            patch.object(collector, "rest_pages", side_effect=[inline, [human], []]),
        ):
            comments, warnings = collector.collect_comments("ddmms/ml-peg", pull)
        self.assertTrue(warnings)
        self.assertEqual([c["id"] for c in comments], ["inline-1", "review-1"])
        self.assertTrue(comments[0]["resolved"])
        self.assertIsNone(comments[1]["resolved"])
        counts = collector.summarize_topics(
            [{"number": 7, "author": "author", "comments": comments}]
        )["explicit_precision"]
        self.assertEqual(counts["comment_count"], 2)
        self.assertEqual(counts["pull_count"], 1)
        self.assertEqual(counts["contributor_count"], 1)
