---
name: mlpeg-review-pr
description: Review one ddmms/ml-peg pull request or local diff for benchmark correctness, calculator integration, scoring and Dash regressions. Use for a merge recommendation with evidence and draft comments.
---

# Review an ML-PEG pull request

## Establish the review scope

Check the requested PR's base and head against the local checkout. Use the
merge-base diff. Inspect the specific head in isolation if the user has a
different branch or local edits. Read the PR description, checks, reviews,
discussion and inline threads when available. With GitHub CLI, use
`gh pr view` for conversation metadata and the GraphQL `reviewThreads`
connection for resolution and outdated status. Check pagination on large PRs.

Keep the review read-only on GitHub. Verify human and automated suggestions
against the current diff, the pinned backend and the repository's conventions.
Distinguish regressions introduced by the PR from inherited issues. Reproduce
a suspected regression on the base when attribution is uncertain.

## Follow the affected paths

### Benchmark changes

- Compare with a benchmark measuring a similar observable. Follow a system ID
  through raw calculation outputs, analysis, table, plot and structure viewer.
  Verify units, sign, normalisation and alignment, including a missing first model.
- Check explicit precision, integer charge and multiplicity, D3 treatment,
  convergence, runtime markers and reproducible input downloads. Test a failed
  system. A required failure must propagate through the score even if all other
  systems succeed. Distinguish deliberate element filtering.
- Check that saved outputs retain raw component values so analysis can recompute
  the observable without loading the model. For benchmark runs include
  `--run-mock --models <model>` unless the user excludes mock outputs.
- Read the affected `metrics.yml` and `citations.yml` in full. Resolve each
  DOI, URL and BibTeX key against primary metadata. Check dataset versions,
  reference methods, citation roles and credit against the current schema.
  Report blocked verification explicitly. Skip benchmark citation checks for
  unrelated infrastructure changes.

### Model integrations

Confirm the actual checkpoint, head, licence, trained elements and dispersion
metadata. Compare the adapter with a fresh upstream calculator on the same
geometry. Check both precision orders, periodic stress where supported,
changed cell and atom counts, copies, and recovery after a failed calculation.
At fixed geometry, compare reuse against a fresh calculator after changing
charge or spin. Check that the backend consumes the intended metadata key.
An output cast can hide the actual compute precision.

### Scoring and dashboard changes

Trace weights, thresholds and filters through benchmark stores, category and
test-suite stores, and both summaries. Verify full-precision values independently
of rounded table text. Display filtering should preserve hidden model rows
in the underlying stores.

Use the synthetic app in `tests/app/scoring` when available. Test an off-screen
benchmark, a collapsed card, navigation and reload. For callbacks that write
the same output, hold an older response in Playwright, commit a newer edit,
then release the first response and check the settled scores. Test equal-scoring
columns too. Changing the active metric can require restyling even if the
numerical score stays constant.

## Report

Lead with the merge recommendation and concrete consequences. Separate blocking
findings from optional improvements. For each issue give a file and line, a
minimal reproduction, expected and actual behaviour, and a short suggested PR
comment. Identify synthetic examples. Classify existing comments as actionable,
lower priority, outdated or unsupported and explain why.

Record the reviewed commit, checks run, skips and remaining uncertainty. When
a local review file is wanted, use `pr-reviews/pr-<number>-<slug>.md` in the
ML-PEG checkout and preserve previous reviews.
