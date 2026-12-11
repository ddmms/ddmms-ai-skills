# ML-PEG Rules for Agents

## Execution Guidelines

1. **Environment**:
   - Use `uv` (`uv sync`, `uv run pytest`, `uv run ml_peg ...`) on Python 3.11–3.13.
   - Install conflicting MLIP backend extras in separate environments (e.g. `--extra mace --extra d3`, `--extra orb`, `--extra uma`, `--extra dpa`, `--group aimnet`).

2. **Benchmarks & Calculations**:
   - Set explicit `precision="high"` (static/opt/NEB/phonons) or `precision="low"` (MD).
   - Set integer `atoms.info["charge"]` and `atoms.info["spin"]` before evaluation.
   - Catch per-structure failures and store `np.nan`; verify with `MockCalculator` (`--mock-only`) and `MockErrorCalculator` (`--models-file ml_peg/models/mock_error.yml --no-run-mock`).
   - Include `citations.yml` beside `calc_*.py` and `metrics.yml` beside `analyse_*.py`.

3. **Analysis & App**:
   - Save element coverage via `write_struct_info` or `get_struct_info` to `OUT_PATH / "info.json"`.
   - Use exact canonical `level_of_theory` strings in `models.yml` and `metrics.yml`.
   - Verify scoring and UI changes with `uv run pytest tests/test_scoring_contract.py tests/app/scoring -q`.

4. **Upstream References**:
   - [ML-PEG Documentation](https://ddmms.github.io/ml-peg/) | [GitHub Repository](https://github.com/ddmms/ml-peg) | Context7: `/ddmms/ml-peg`.
