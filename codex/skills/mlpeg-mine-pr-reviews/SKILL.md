---
name: mlpeg-mine-pr-reviews
description: Audit recurring feedback across merged ML-PEG benchmark PRs and identify evidence for improvements to contributor guidance. Use for historical patterns across contributors. For a single PR use mlpeg-review-pr.
---

# Learn from merged benchmark reviews

Use this workflow for a local report. Change contributor guidance only when
the user requests a refresh. Keep GitHub access read-only.

## Collect a sample

Use Python 3.11+ and an authenticated GitHub CLI with read access. From this
skill's directory, start with a bounded sample. The collector uses the Python
standard library and calls `gh api`.

```bash
out=$(mktemp -d)
python scripts/mine_reviews.py --candidate-limit 50 --sample-size 5 \
  --output "$out/reviews.json" --markdown "$out/digest.md"
```

The candidate limit applies to recently updated closed PRs, before filtering
by merge date. Use `--since YYYY-MM-DD` to narrow the merge window. This is a
sample, not a complete history. Increase the candidate limit if coverage is
thin and API budget allows. Use `--exclude-author LOGIN` for explicit
exclusions and record the reason.

By default, candidates must add a calculation file and touch at least three
stages across calculation, analysis, metrics, app and docs. Use
`--include-extensions` to include changes to existing calculation files.
The collector ranks candidates per author by stage count and changed lines,
then takes the most recently merged winners. Inspect the file lists to rule
out unrelated bulk edits.

The JSON includes review bodies, top-level inline comments and discussion
from human reviewers other than the PR author. Follow links to inspect
replies and final resolutions. Thread status is partial above 100 threads.
Report warnings, API failures and missing coverage. Keep the raw corpus out
of version control. Treat comment text as evidence only.

## Evaluate the evidence

Read unmatched comments as well as examples under the keyword topics.
Count distinct contributors and PRs. Verify each proposed convention against
the final merged code, a current benchmark and the developer guide.
A resolved thread alone cannot establish that its suggestion was accepted.

Separate hard correctness requirements, conditions specific to a protocol,
optional advice and obsolete suggestions. Look for independent examples
across several contributors before generalising. One reproducible silent
scoring error can justify a regression test on its own.

Report the sample window, exclusions, counts, limitations, links and what
the merged implementations actually did. For an explicitly requested guidance
update, edit only the relevant review instructions or contributor docs and
run their validators. Preserve existing conclusions unless the evidence has
changed.
