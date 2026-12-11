---
name: ml-peg-run
description: >-
  Run ML-PEG benchmark calculations (ml_peg calc), analysis (ml_peg analyse), incremental --update runs,
  speed markers, mock/error validation, runtime profiling, and the local Dash app (ml_peg app).
  Use this skill when executing MLIP benchmarks or regenerating tables and plots in ddmms/ml-peg.
---

# ML-PEG: Running Calculations, Analysis & App

Both `ml_peg calc` and `ml_peg analyse` are Typer wrappers around `pytest`, supporting test discovery by category/benchmark, model selection, speed markers, and extra pytest arguments.

---

## 1. Running Calculations (`ml_peg calc`)

```bash
# Single benchmark and model
ml_peg calc --category surfaces --test S24 --models mace-mp-0b3

# Multiple models (comma-separated)
ml_peg calc --test X23 --models mace-mp-0a,orb-v3-consv-inf-omat

# Custom models YAML file
ml_peg calc --category molecular_crystal --test X23 --models-file my_models.yml --models my-mace-model

# Filter by benchmark framework tag (from ml_peg/app/utils/frameworks.yml)
ml_peg calc --framework mlip_audit --models mace-mp-0a
```

### Speed Markers & Runtime Control

Every calculation carries one of five speed markers (per model on a GPU):

| Marker | Typical GPU Runtime | Included by Default? | CLI Flag to Include |
| :--- | :--- | :---: | :--- |
| `fast` | Seconds to minutes | Yes | Default (or `-m fast`) |
| `medium` | Tens of minutes | Yes | Default (or `-m medium`) |
| `slow` | Hours | No | `--run-slow` |
| `very_slow` | 10 hours to a day | No | `--run-very-slow` |
| `multi_day` | Multiple GPU days | No | `--run-multi-day` |

Extra pytest flags pass directly through `ml_peg calc`:
```bash
# Run only fast tests
ml_peg calc --category bulk_crystal --models mace-mp-0a -m fast

# Profile benchmark runtimes
ml_peg calc --category surfaces --test S24 --models mace-mp-0a --durations=0
```

### Mock & Error Testing

`ml_peg calc` runs `MockCalculator` (returning 0 for energies/forces/stresses) by default alongside requested models so elemental composition and hover metadata are always captured:

```bash
# Run only the mock baseline (fast sanity check, no MLIP required)
ml_peg calc --test X23 --mock-only

# Skip mock calculator
ml_peg calc --test X23 --models mace-mp-0a --no-run-mock

# Test graceful error handling with MockErrorCalculator
ml_peg calc --test X23 --models-file ml_peg/models/mock_error.yml --no-run-mock
```

Note: `ml_peg calc` automatically prints the citations required for every benchmark executed (from each benchmark's `citations.yml`).

---

## 2. Running Analysis (`ml_peg analyse`)

```bash
# Analyse specific benchmark and models (overwrites saved tables/plots)
ml_peg analyse --category surfaces --test OC157 --models mace-mp-0b3,orb-v3-consv-inf-omat

# Equivalent direct pytest call
pytest -vvv ml_peg/analysis/surfaces/OC157/analyse_OC157.py --models mace-mp-0b3,orb-v3-consv-inf-omat
```

### Incremental Updates (`--update`)

By default, analysing a subset of models rebuilds tables/plots from scratch and drops unanalysed models. To **add or refresh a single model** while preserving existing rows and traces:

```bash
ml_peg analyse --category surfaces --test OC157 --models my-new-model --update
```

What `--update` does:
- Preserves rows for unanalysed models in `@build_table` JSONs and traces in `@plot_parity` (and bespoke figures using `merge_saved_traces` / `merge_saved_models`).
- Recalculates scores, weights, thresholds, tooltips, axis limits, and parity lines across all preserved and new models.

**Critical Caveats**:
1. **Models file must list ALL models to keep**: Only models defined in `models.yml` (or `--models-file`) are preserved. Passing a `--models-file` containing only your new model deletes every other model's saved results (a warning is emitted).
2. **No concurrent updates on the same benchmark**: `--update` reads, mutates, and rewrites each saved JSON file. Pass multiple models together (`--models m1,m2 --update`) or run updates sequentially.

---

## 3. Launching the Interactive App (`ml_peg app`)

```bash
# Launch full app on http://localhost:8050
ml_peg app

# Launch a single category or benchmark on a custom port
ml_peg app --category nebs --port 8060
ml_peg app --category molecular_crystal --test X23 --port 8051 --no-debug
```

Note: Passing `--models` to `ml_peg app` only controls which models have interactive callbacks built; it does not filter models out of tables, scores, or summaries.

---

## References

- [Running tests guide](https://ddmms.github.io/ml-peg/developer_guide/running.html)
- [Element filtering & mock calculators](https://ddmms.github.io/ml-peg/developer_guide/filter.html)
- [cli_overview.md](https://github.com/ddmms/ddmms-ai-skills/blob/main/ml-peg/skills/ml-peg-core/references/cli_overview.md)
