# ML-PEG Multi-Agent Execution Rules

When working with `ddmms/ml-peg` (running benchmarks, analysing results, adding models, or contributing new benchmarks):

1. **Python Environment & Conflicting Model Extras**:
   - ML-PEG requires Python `>=3.11,<3.14` and uses `uv` for dependency management (`uv sync`, `uv run ...`).
   - MLIP backend extras conflict with one another (declared in `[tool.uv].conflicts` in `pyproject.toml`). Install only one conflicting backend family per environment, e.g. `uv sync --extra mace --extra d3`, `uv sync --extra orb`, `uv sync --extra dpa`, or `uv sync --group aimnet`.

2. **Calculation Conventions**:
   - Always pass explicit calculator precision: `precision="high"` for static calculations, geometry optimisations, NEBs, and phonons; `precision="low"` for long molecular dynamics.
   - Ensure `atoms.info["charge"]` and `atoms.info["spin"]` (spin multiplicity) are set as integers on every `Atoms` object before evaluation (neutral singlets: `charge=0`, `spin=1`).
   - Catch per-system exceptions, emit a warning with model/system context, and record `np.nan` (or failure metadata) so remaining systems continue. Never silently drop failed systems or substitute `0`.
   - Download input datasets at runtime via `download_s3_data` (default, STFC Echo S3 bucket `ml-peg-data`) or pinned `download_github_data`; never commit large datasets to git.
   - Label every benchmark calculation with one of the 5 speed markers (`fast`, `medium`, `slow`, `very_slow`, `multi_day`).

3. **Analysis & Incremental Updates**:
   - Propagate failed required results as `NaN` into aggregate metrics.
   - Save elemental composition metadata (`write_struct_info` or `get_struct_info` → `OUT_PATH / "info.json"`) so the app's element filter works.
   - When running `ml_peg analyse --models <model> --update`, ensure `--models-file` (or `models.yml`) defines **all** models to preserve, and never run concurrent `--update` processes on the same benchmark.

4. **Models & Levels of Theory**:
   - Use exact canonical `level_of_theory` strings (e.g. `PBE`, `r2SCAN`, `PBEsol`, `ωB97M-V/def2-TZVPD`, `Experimental`, `null`) in both `models.yml` and `metrics.yml`.
   - Always quote element symbols in `additional_supported_elements` (especially `"No"` so YAML does not parse it as boolean `false`).
   - Set `trained_on_dispersion` explicitly on every model entry; never put dtype arguments inside `kwargs` (use `overwrite_dtype` instead).

5. **Code Quality & Testing**:
   - All Python files require `from __future__ import annotations`, NumPy-style docstrings, and `ruff` compliance.
   - After editing app controls, callbacks, or scoring logic, run `uv run pytest tests/test_scoring_contract.py tests/app/scoring -q` (and `tests/app` with Playwright Chromium).

6. **Live Documentation**:
   - Reference [ML-PEG Documentation](https://ddmms.github.io/ml-peg/), [ML-PEG Repository](https://github.com/ddmms/ml-peg), live guide [ml-peg.stfc.ac.uk](https://ml-peg.stfc.ac.uk), or Context7 library ID `/ddmms/ml-peg`.
