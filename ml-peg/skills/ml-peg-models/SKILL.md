---
name: ml-peg-models
description: >-
  Add, configure, and validate MLIP models in ddmms/ml-peg: models.yml schema, custom --models-file registries,
  dispersion_kwargs, overwrite_dtype, element coverage (datasets and additional_supported_elements),
  adding new model families (GenericASECalc, SumCalc, load_models, MODEL_KEYS, FORWARDED_KWARGS), and
  pyproject.toml conflicting extras. Use when registering a new MLIP or debugging model loading.
---

# ML-PEG: Models Registry & Adding New MLIPs

ML-PEG loads model definitions from `ml_peg/models/models.yml` (or a user-supplied `--models-file`). Models from an already supported family or any standard ASE calculator only require a YAML entry.

---

## 1. Model Entry Format (`models.yml`)

```yaml
my-mace-model:
  module: mace.calculators
  class_name: mace_mp
  device: auto
  trained_on_dispersion: false
  level_of_theory: PBE
  datasets: [MPtrj]
  additional_supported_elements: ["H", "C", "N", "O"]
  kwargs:
    model: /absolute/path/to/my_checkpoint.model
    head: default
  dispersion_kwargs:
    xc: pbe
    damping: bj
```

### Field Rules

- **`module` & `class_name`** *(required)*: Python module and class/factory name. `load_models` dispatches dedicated wrappers by `class_name`; unmatched names fall through to `GenericASECalc`.
- **`device`**: `auto` (recommended: GPU if available else CPU), `cuda`, `cpu`, or `null` (use `null` with an explanatory comment for calculators without a `device` argument, e.g. `grace_fm`, `DP`, `LennardJones`).
- **`trained_on_dispersion`** *(required)*: `true` if training data already included dispersion; `false` allows benchmarks calling `add_d3_calculator` to append `TorchDFTD3Calculator`.
- **`level_of_theory`**: Exact canonical string matching `docs/source/developer_guide/levels_of_theory.rst` (e.g. `PBE`, `r2SCAN`, `PBEsol`, `B97-3c`, `ωB97M-V`, `ωB97M-V/def2-TZVPD`). Append `+D3` only when the training data itself included D3.
- **`datasets`**: Case-sensitive list of keys in `ml_peg/app/data/element_coverage.json` (union of covered elements), or `null` for private datasets.
- **`additional_supported_elements`**: Extra element symbols beyond `datasets`. **Always quote every symbol** (unquoted `No` is parsed by YAML as boolean `false`, dropping nobelium!).
- **`kwargs`**: Forwarded to the calculator constructor and validated against its signature (plus `FORWARDED_KWARGS` and `PASSTHROUGH_KWARGS`). **Never put dtype arguments in `kwargs`** — they are rejected.
- **`overwrite_dtype`**: Overrides `precision="low"`/`"high"` mapping (e.g. `float64`, Orb precision strings, or `-fp64` suffix for `grace_fm`). Ignored with a warning by backends without a dtype argument (`DP`, `SevenNet`, `Vivace`).
- **`dispersion_kwargs`**: Optional `TorchDFTD3Calculator` settings (`xc`, `damping`, `cutoff`, `dtype`, `device`, and display-only `label`). Setting anything other than `label` when `trained_on_dispersion: true` emits a warning.

---

## 2. Empirical Element Coverage

To determine supported elements for a new model:
```bash
uv sync --extra <backend>
uv run python ml_peg/models/element_coverage/find_supported_elements.py
uv run python ml_peg/models/element_coverage/compare_supported_elements.py
```

---

## 3. Adding a New Model Family (Developer Workflow)

1. **Optional dependency in `pyproject.toml`**:
   Add a pinned extra under `[project.optional-dependencies]` and declare incompatible backends in `[tool.uv].conflicts`, then run `uv lock && uv sync --extra <family> --extra d3`.
2. **Calculator wrapper in `ml_peg/models/models.py`**:
   - Subclass `GenericASECalc` if the calculator is callable as `class_name(**kwargs)` and only needs precision mapping or setup (like `UPETCalc`, `GraceCalc`).
   - Subclass `SumCalc` directly for bespoke two-stage construction (like `OrbCalc`, `FairChemCalc`, `SevenNetCalc`, `VivaceCalc`).
   - Implement `get_calculator(self, *, precision, **kwargs)`: call `check_precision(precision)`, import the backend lazily inside `get_calculator` via `import_calculator(self.module, self.class_name)`, validate with `check_kwargs` (or `split_kwargs` for two-stage loaders), and respect `self.default_dtype` (`overwrite_dtype`).
   - If a valid backend argument is rejected by `check_kwargs`, register it in `FORWARDED_KWARGS` (forwarded to another class) or `PASSTHROUGH_KWARGS` (read directly from `**kwargs`).
3. **Dispatch in `ml_peg/models/get_models.py`**:
   Add a `case "<ClassName>":` branch in `load_models(...)` forwarding all supported fields. If adding a new top-level YAML key, register it in `MODEL_KEYS`.
4. **Documentation notes**:
   Add the new family to `docs/source/user_guide/model_notes.yml` (required or the Sphinx docs build fails).
5. **Verify**:
   ```bash
   ml_peg list models --models-file my_models.yml
   ml_peg calc --category molecular_crystal --test X23 --models-file my_models.yml --models my-new-model
   ml_peg analyse --category molecular_crystal --test X23 --models my-new-model --update
   ```

See [models_registry.md](https://github.com/ddmms/ddmms-ai-skills/blob/main/ml-peg/skills/ml-peg-models/references/models_registry.md) for the full list of currently registered models and supported calculator classes.
