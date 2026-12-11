---
name: ml-peg-add-benchmark
description: >-
  End-to-end developer guide for adding a new benchmark to ddmms/ml-peg: metrics.yml thresholds and
  levels of theory, citations.yml credits, pytest calculation scripts (calc_*.py), analysis scripts
  (analyse_*.py with @build_table, @plot_parity, element filtering, --update support), and Dash app
  modules (app_*.py with BaseApp and framework tags). Use when implementing or reviewing a new benchmark.
---

# ML-PEG: Adding a New Benchmark

Adding a benchmark to ML-PEG spans 5 coordinated artifacts across `calcs/`, `analysis/`, and `app/`.

---

## 1. Define Metrics (`ml_peg/analysis/<category>/<benchmark>/metrics.yml`)

```yaml
metrics:
  MAE:
    good: 0.0
    bad: 100.0
    weight: 1.0          # Optional, defaults to 1.0
    unit: kJ/mol
    tooltip: "Mean Absolute Error across all systems"
    level_of_theory: DMC  # Must match canonical string exactly!
```

- Set `good` and `bad` from **scientific considerations** (e.g. reference uncertainty vs. qualitatively unreliable), not the spread of current models.
- `level_of_theory` is matched **exact case-sensitive string** against `models.yml`. See [levels_of_theory.md](https://github.com/ddmms/ddmms-ai-skills/blob/main/ml-peg/skills/ml-peg-add-benchmark/references/levels_of_theory.md).

---

## 2. Record Citations (`ml_peg/calcs/<category>/<benchmark>/citations.yml`)

```yaml
implementers:
  - name: A. Implementer
    github: aimplementer
    email: aimplementer@example.org  # optional
contributors: []
citations:
  - key: author-2025-benchmark
    role: benchmark_method  # benchmark_method | inspired_by | reference_data | reference_method | upstream_framework
    title: The benchmark paper
    authors: [A. Author, B. Author]
    year: 2025
    doi: 10.1234/example
    url: https://example.org/benchmark
```

- Registered source frameworks (`type: framework`) are added automatically via framework tags; paper tags must be listed explicitly in `citations.yml`.

---

## 3. Write Calculation Script (`ml_peg/calcs/<category>/<benchmark>/calc_<benchmark>.py`)

Key rules:
- Parametrize over `MODELS = load_models(current_models)` using `@pytest.mark.parametrize("mlip", MODELS.items())`.
- Request explicit precision: `model.get_calculator(precision="high")` for static/opt/NEB/phonons; `precision="low"` for long MD.
- Set integer `atoms.info["charge"]` and `atoms.info["spin"]` (neutral singlet: `0` and `1`) before evaluation; preserve non-trivial input values.
- Download inputs inside the test via `download_s3_data(key="inputs/<cat>/<bench>/<file>.zip", filename="<file>.zip")` (preferred) or pinned `download_github_data(...)`.
- Catch per-structure/system exceptions, emit `warnings.warn(...)` with model/system context, and record `np.nan` so remaining systems continue.
- Write raw ASE structures/trajectories to `OUT_PATH / model_name` (`Path(__file__).parent / "outputs"`). Compute derived metrics during analysis, not in `calc_*.py`.
- Apply D3 via `add_d3_calculator` when consistent with the reference protocol.
- Add a speed marker (`@pytest.mark.fast`, `medium`, `slow`, `very_slow`, or `multi_day`).

Validate error handling and mock baseline:
```bash
ml_peg calc --category <cat> --test <bench> --mock-only
ml_peg calc --category <cat> --test <bench> --models-file ml_peg/models/mock_error.yml --no-run-mock
```

---

## 4. Write Analysis Script (`ml_peg/analysis/<category>/<benchmark>/analyse_<benchmark>.py`)

- Read from `CALC_PATH = CALCS_ROOT / <cat> / <bench> / "outputs"` and write to `OUT_PATH = APP_ROOT / "data" / <cat> / <bench>`.
- Load thresholds/tooltips/weights via `load_metrics_config(METRICS_CONFIG_PATH)`.
- Use `@plot_parity(...)` (returns `{"ref": [...], model_name: [...]}`) and `@build_table(...)` (returns `{"Metric": {model_name: value}}`).
- **Tolerate missing models and failed systems**: load reference data once independently of which model ran; propagate failed required results as `np.nan` (never substitute `0` or silently filter out failures).
- **Save element metadata** for app filtering:
  - Per-structure/point (preferred for partial filtering): `get_struct_info(calc_path=CALC_PATH, glob_pattern="*.xyz", index="0", include_filenames=True, out_path=OUT_PATH, info_keys=[...])`
  - Combined set: `write_struct_info(data_path=CALC_PATH / "mock" / "struct.extxyz", out_path=OUT_PATH, index=0)`
- **Support `--update` for bespoke figures**: call `merge_saved_traces(fig, filename, panel_keys=...)` or `merge_saved_models(model_data, filename, key=...)` and assign trace colours with `get_model_colour(model, colours)`.

---

## 5. Build Dash App Module (`ml_peg/app/<category>/<benchmark>/app_<benchmark>.py`)

- Subclass `BaseApp` and pass `info_path=DATA_PATH / "info.json"` to enable element filtering.
- Load only pre-computed JSONs, plots, and structures from `ml_peg/app/data/<cat>/<bench>/` (never read `calcs/.../outputs` inside app imports).
- Reuse `plot_from_*` and `struct_from_*` callback helpers; keep plot points, hover labels, filenames, and structures in deterministic order.
- Set `framework_ids` (and optionally `include_ml_peg=False`) if the benchmark belongs to an external framework or paper group defined in `ml_peg/app/utils/frameworks.yml`.

See [benchmark_template.py](https://github.com/ddmms/ddmms-ai-skills/blob/main/ml-peg/skills/ml-peg-add-benchmark/examples/benchmark_template.py) and [levels_of_theory.md](https://github.com/ddmms/ddmms-ai-skills/blob/main/ml-peg/skills/ml-peg-add-benchmark/references/levels_of_theory.md) for a copyable skeleton and exact theory strings.
