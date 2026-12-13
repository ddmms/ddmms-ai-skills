---
name: mlpeg-new-benchmark
description: Build or extend an ML-PEG benchmark for a dataset or property, including the calculation, analysis, metrics, citations and Dash app. Use for benchmark authoring in ddmms/ml-peg.
---

# Add an ML-PEG benchmark

## Establish what will be scored

Read the checkout's developer guide and follow a comparable benchmark from
`ml_peg/calcs` through `ml_peg/analysis` to `ml_peg/app`. Compare the physical
protocol and data shape as well as the category. A barrier profile needs different
outputs and interactions from a set of independent single points.

Identify the input structures, independent systems, target observable, reference
source, units, charge and spin, dispersion treatment and acceptance criteria.
For a reference-free diagnostic, define the physical condition being tested.
Ask for missing scientific decisions that cannot be established from the supplied
material. Avoid inferring useful error thresholds from the spread of model scores.

## Calculation

In `ml_peg/calcs/<category>/<benchmark>/calc_<benchmark>.py`:

- Load models with `load_models(current_models)` and parametrise the calculation
  over `MODELS.items()`. Build the calculator once per model. Request
  `precision="high"` for static calculations and optimisations or
  `precision="low"` for long MD unless the protocol requires otherwise.
- Fetch inputs inside the run function. Check that the archive's internal root
  matches the path used after `download_s3_data`. Pin external releases.
- Set `atoms.info["charge"]` and `atoms.info["spin"]` to Python integers before
  evaluation. Spin is multiplicity. Preserve open-shell and fragment states.
  Use `model.add_d3_calculator(calc)` only when the protocol calls for D3.
- Save raw observations under the benchmark's `outputs/<model>/`. Prefer ASE
  extxyz or trajectories with stable system identifiers, units and metadata.
  Retain every component needed to reconstruct a derived value, such as both
  fragment energies and the complex energy for a binding energy.
- Bound iterative work and check actual convergence. Record failed systems,
  warn and continue independent work. Select runtime markers from the checkout.
- Add `citations.yml` alongside the calculation. Check the current schema in
  `ml_peg/utils/citations.py`. Distinguish input structures, reference values,
  algorithms and contributor credit.

## Analysis

In `ml_peg/analysis/<category>/<benchmark>/analyse_<benchmark>.py`, use
`get_model_names(current_models)` and consume saved outputs so analysis works
without model dependencies. Build a canonical sequence of system IDs. Load
references once, align by ID and detect duplicate or missing results before
computing errors. A failed required point must invalidate its aggregate.
Apply intentional element exclusions separately.

Define `metrics.yml` alongside the analysis. Match the checkout's
`load_metrics_config` and `@build_table` contracts. Check names, units, tooltips,
weights, good/bad direction, level of theory and any required reference category.
Test both endpoints with hand-calculated data. Use shared metric functions.

Choose parity plots for small comparisons, density plots for crowded datasets
and curves for ordered scans. Keep metadata, structures and point indices aligned
when writing plots and `info.json`. Check what happens when the first model
has no outputs.

## App and verification

In `ml_peg/app/<category>/<benchmark>/app_<benchmark>.py`, follow the comparable
`BaseApp` and `get_app` implementation. Use the existing table-column or
table-cell callbacks and link scatter points to structures when informative.
Trace a click to a known model, system and frame. Register the category and
app attribution using the checkout's conventions. Document inputs, reference
provenance, scoring and measured runtime where available.

For an authorised smoke run, select an installed model and set the variables
below. Check the CLI help for any required speed flags.

```bash
ml_peg calc --category "$category" --test "$benchmark" --run-mock --models "$model"
ml_peg analyse --category "$category" --test "$benchmark" --models "$model"
```

Check that mock and model outputs exist before analysis. The mock supplies
reference data for many benchmarks and is selected with a flag. Validate
a known result independently, a missing or failed system, and an app interaction.
Report any stages skipped. Keep generated outputs and credentials out of commits.
