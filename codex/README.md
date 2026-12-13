# Codex skills for ML-PEG

These four workflows target a checkout of [ddmms/ml-peg](https://github.com/ddmms/ml-peg).
Each directory under [skills](./skills) is independently installable. The
existing [Antigravity group](../ml-peg/README.md) has its own installation
and update process.

| Skill | Example prompt |
| --- | --- |
| [Add a model](skills/mlpeg-add-model/SKILL.md) | Use `$mlpeg-add-model` to integrate this checkpoint and verify its precision, element coverage and dispersion handling. |
| [Build a benchmark](skills/mlpeg-new-benchmark/SKILL.md) | Use `$mlpeg-new-benchmark` to turn this dataset into a benchmark with a parity plot and a clickable structure viewer. |
| [Review a PR](skills/mlpeg-review-pr/SKILL.md) | Use `$mlpeg-review-pr` to check this PR for scoring regressions and draft review comments locally. |
| [Analyse review history](skills/mlpeg-mine-pr-reviews/SKILL.md) | Use `$mlpeg-mine-pr-reviews` to identify recurring benchmark mistakes in merged PRs and link the evidence. |

## Install

From the root of a local clone of this repository, set `project` to your
ML-PEG checkout. This copies only missing skills into the project's
[Codex skills directory](https://developers.openai.com/codex/skills/).

```bash
project=/path/to/ml-peg
destination="$project/.agents/skills"
mkdir -p "$destination"
for source in codex/skills/mlpeg-*; do
    target="$destination/${source##*/}"
    if [ -e "$target" ] || [ -L "$target" ]; then
        echo "Skipping existing $target"
        continue
    fi
    cp -R "$source" "$target"
done
```

For just one skill, copy its directory instead. Open the ML-PEG checkout
in Codex and type `$` to find the installed skills. Check for an existing
user-wide copy if a name appears twice.

The review workflows use GitHub in read-only mode. The history collector
requires Python 3.11+ and an authenticated `gh` CLI. It writes local JSON
and optional Markdown. See the [collector instructions](skills/mlpeg-mine-pr-reviews/SKILL.md)
for sampling limits. The other skills use the target checkout's development
environment and whichever model dependencies the task needs.

## Test the collector

Run the offline tests from the root of this repository.

```bash
python -m unittest discover -s codex/tests
```
