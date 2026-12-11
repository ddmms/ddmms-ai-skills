---
name: ml-peg-scoring-app
description: >-
  Scoring, normalisation, Dash app interactivity, framework tags, and Playwright browser/scoring
  regression testing in ddmms/ml-peg. Use when customizing metric thresholds/weights, adding custom
  normalisers, editing Dash callbacks, or testing UI and score propagation.
---

# ML-PEG: Scoring, Normalisation & App Testing

---

## 1. 5-Level Scoring Hierarchy

1. **Raw metric values**: Physical errors or quantities with units (e.g., MAE in kJ/mol).
2. **Normalised metric scores `[0, 1]`**: Linearly mapped between `good` (score `1.0`) and `bad` (score `0.0`) from `metrics.yml`, capped at `0.0` and `1.0` outside the thresholds.
   - Example: `good = 1.0`, `bad = 5.0` → raw `<= 1.0` gives `1.0`, `3.0` gives `0.5`, `>= 5.0` gives `0.0`.
   - Custom normalisers can be added in `ml_peg/analysis/utils/utils.py`.
3. **Benchmark scores**: Weighted average of normalised metric scores within a benchmark (`weight` in `metrics.yml`, default `1.0`).
4. **Category scores**: Weighted average of benchmark scores within a category.
5. **Overall scores**: Weighted average of category scores across the guide.

Users can interactively adjust thresholds, weights, and toggle "Show normalised scores" in the Dash UI; edits propagate across benchmark, category, framework, and overall tables.

---

## 2. Level-of-Theory Mismatch Flags

When a model's `level_of_theory` (`models.yml`) does not exactly match any metric's `level_of_theory` (`metrics.yml`), the benchmark table displays a coloured warning triangle. Priority when multiple mismatches exist:

1. **Red — DFT functional mismatch** (e.g. model `PBE`, benchmark `r2SCAN`)
2. **Amber — High-level theory mismatch** (e.g. benchmark `CCSD(T)/CBS`, `DMC`, `MP2`)
3. **Green — Experimental reference mismatch** (benchmark `Experimental`)
4. **None** — `level_of_theory: null` (physicality / reference-free metrics)

---

## 3. Framework Credit & Custom Group Tags

To group benchmarks by an external framework (e.g. `mlip_audit`) or paper collection:
1. Add an entry in `ml_peg/app/utils/frameworks.yml` (`label`, `color`, `text_color`, `url`, optional square `.svg`/`.png`/`.jpg` `logo`).
2. Pass `framework_ids` (string or list of strings) to the benchmark app constructor (`include_ml_peg=True` by default adds the `ml_peg` badge automatically).

Framework pages reuse the same benchmark tables and controls, so weight/threshold edits stay synchronized with category pages.

---

## 4. Testing Scoring & App Interactivity

Whenever modifying scoring logic, app controls, callbacks, or filters, run both the numerical scoring contract tests and browser UI regression tests:

```bash
# One-time Playwright Chromium setup
uv run playwright install chromium

# Fast focused scoring tests (small synthetic dataset)
uv run pytest tests/test_scoring_contract.py tests/app/scoring -q

# Full numerical + browser UI suite (downloads pinned ui-fixture-v*.zip to ~/.cache/ml_peg)
uv run pytest tests/test_scoring_contract.py tests/app -q

# Debugging failures with headed browser or traces/screenshots
uv run pytest tests/app/scoring --headed -q
uv run pytest tests/app --tracing=retain-on-failure --screenshot=only-on-failure --output=test-results -q
```

### Browser Test Fixture Versioning
- `tests/app/conftest.py` downloads a pinned, SHA-256-verified subset (`tests/ui-fixture-v1.zip` in S3 `ml-peg-data`).
- **Never overwrite an existing fixture version in S3.** Publish a new version (`ui-fixture-v2.zip`), upload with `ml_peg upload --key tests/ui-fixture-v2.zip ...`, and update `FIXTURE_VERSION` and `FIXTURE_SHA256` in `tests/app/conftest.py`.
- Verify exact benchmark, category, framework, and overall scores—not just that a value changed—and verify edits survive navigation and interact cleanly with model and element filters.

---

## References

- [Benchmark scoring & normalisation](https://ddmms.github.io/ml-peg/developer_guide/scoring_and_normalisation.html)
- [Adding new interactivity & UI testing](https://ddmms.github.io/ml-peg/developer_guide/add_interactivity.html)
- [Data & browser test fixtures](https://ddmms.github.io/ml-peg/developer_guide/data.html)
