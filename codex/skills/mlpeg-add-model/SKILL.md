---
name: mlpeg-add-model
description: Add or harden a machine-learning interatomic potential in the ML-PEG model registry, including its optional dependency, calculator wrapper, precision behavior, D3 metadata, element coverage, documentation, and tests. Use when implementing a new model family or checkpoint in ddmms/ml-peg, or when auditing whether an existing model integration is robust. Do not use for adding a benchmark.
---

# Add an ML-PEG model

Verify the exact model requested. Treat model identity, precision, training domain, dispersion, supported elements, and licensing as correctness properties.

## Inspect the checkout

Trace a comparable family through `ml_peg/models/get_models.py`,
`ml_peg/models/models.py`, `ml_peg/models/models.yml`, `pyproject.toml` and
`uv.lock`. Read `docs/source/developer_guide/add_models.rst` and inspect
the registry tests and backend-specific tests on the target branch.

## Establish the model contract first

Use primary upstream documentation, the official model card, and the installed API. Record:

- exact model family, checkpoint/variant, release or immutable revision, and checksum where available
- package and minimum compatible version
- license, access restrictions, authentication, and commercial-use restrictions
- training datasets, chemical domain, and level of theory
- whether dispersion is already represented in the training labels
- authoritative trained element coverage, distinct from the backend's type map
- supported tasks or heads, charge/spin conventions, PBC support, and advertised outputs
- supported devices and numerical precisions.

Resolve ambiguity before coding. A mutable branch URL, an unspecified “latest” checkpoint, or a backend name without an exact model is not reproducible enough.

## Choose the integration shape

Use the generic calculator only when its arguments genuinely control the upstream calculator as ML-PEG expects. Inspect the upstream constructor and runtime behavior. Do not infer support because it accepts `**kwargs`.

Add a model-specific wrapper and route it in `load_models()` when any of these apply:

- ML-PEG's `precision` must be translated, restricted, or ignored explicitly
- a registry alias or checkpoint must be resolved or downloaded
- device, task/head, charge/spin, or output options need translation
- the calculator accepts irrelevant keywords silently
- state can leak between calculator constructions
- availability needs a backend-specific check or error message.

Keep downloads in the backend/model mechanism where possible. Do not commit weights. Prefer a pinned alias or checksum-backed cache and produce a clear error for missing credentials, license acceptance, dependency, or hardware.

## Add dependency and registry metadata

1. Reuse an existing dependency where possible. For a new backend add an optional extra in `pyproject.toml` or follow the dependency group pattern for a Git pin. Pin or bound it narrowly enough to reproduce a working integration.
2. Account for Python/platform markers and conflicts with other extras.
3. Regenerate `uv.lock` and check it with `uv lock --check`.
4. Add the model to `ml_peg/models/models.yml` with a stable ML-PEG name and the exact class/module and constructor arguments.
5. Set metadata deliberately:
   - `datasets` must use exact keys from `ml_peg/app/data/element_coverage.json`
   - use explicit additional elements only when authoritative evidence supports them
   - `level_of_theory` describes the training labels, not an optional runtime D3 correction
   - `trained_on_dispersion` reports whether dispersion is already in the learned labels
   - use `overwrite_dtype` only when the checkpoint has a fixed or restricted precision
   - specify the correct device policy and model task/head.
6. Add a new entry to `element_coverage.json` only for a genuinely new, documented dataset coverage definition.

Keep model registration separate from benchmark attribution in `ml_peg/app/utils/test_suites.yml`.

## Prove precision end to end

Trace the user's requested `low` or `high` precision through the ML-PEG wrapper into the upstream runtime. Never treat successful construction or a captured keyword as proof.

For each supported precision, run a real calculation on a small, perturbed, representative structure and check finite energy, forces and any supported periodic stress. Then inspect the strongest backend-specific evidence available:

- model parameters, buffers, or graph state dtype
- dtype at the model's input or first compute boundary
- returned array dtype only if the backend preserves compute dtype
- a numerical precision probe when result containers always upcast.

Some backends return float64 arrays after float32 computation, so output dtype alone can lie. Others mutate shared configuration when selecting an fp64 checkpoint. Test construction and execution in both directions, especially `high` followed by `low`, and test `overwrite_dtype` if used.

If a model is fixed to float32, make that explicit in the wrapper and registry, warn or document the mapping, and do not claim that ML-PEG's `high` selection runs float64. If high precision is unsupported, decide whether to map it transparently or fail clearly based on established repository behavior.

Guard heavyweight/download tests so ordinary CI does not unexpectedly fetch models. Keep a lightweight routing/configuration test in normal CI and an opt-in real-model precision test for each new backend.

## Handle D3 correctly

ML-PEG adds D3 only in benchmarks that call `add_d3_calculator`. It is not a global model option.

- If `trained_on_dispersion: true`, `add_d3_calculator` should leave the calculator unchanged.
- If false, D3-capable benchmarks may wrap it with the repository's sum calculator.
- Set `dispersion_kwargs.xc` to the functional compatible with the model's reference method. Do not assume PBE.
- Keep D3 device and dtype compatible with the base calculator where the implementation permits it.
- Do not append `+D3` to `level_of_theory` merely because a benchmark may add D3 at runtime.

Test both the metadata branch and at least one finite wrapped calculation when D3 is expected to be supported. Avoid double-counting dispersion.

## Establish element coverage honestly

Use the model card or training data definition as the source of truth. A backend type map, embedding table, or successful single-point evaluation can be broader than the model's trained and reliable domain.

Inspect the scripts in `dev/element_coverage/` and run `find_supported_elements.py` in the model extra and compare it with `compare_supported_elements.py`, but interpret this as an acceptance probe, not proof of training coverage. Test:

- representative supported elements
- at least one mixed-element system
- an unsupported element or domain when the upstream calculator rejects one
- the app's derived coverage from `datasets` plus explicit additions.

Document deliberate discrepancies between executable and trained coverage.

## Verify the calculator contract

Run real ASE smoke tests on a structure representative of the model's domain. Check:

- scalar energy, `(n_atoms, 3)` forces, and any supported stress in ASE conventions
- finite values and sensible extensivity/units/sign conventions
- periodic and non-periodic behavior where claimed
- device selection actually reaches the runtime
- exact task/head selection and conservative versus direct-force semantics
- charge and spin metadata requirements
- reuse and `copy()`/`deepcopy()` behavior, because benchmark code may copy calculators
- no unintended global default-dtype, environment, or shared-config mutation
- a useful failure when the optional dependency or checkpoint is unavailable.

For models that support electronic states, compare fresh and reused calculators at fixed coordinates after changing charge or spin. Verify the backend reads the same multiplicity field that the benchmark sets.

Where practical, include a small finite-difference energy/force consistency check. Do not use a successful import as the integration test.

## Update documentation

Follow the checkout’s model documentation generator. Update `docs/source/user_guide/model_notes.yml` and `model_references.bib` where present with the exact variant, source/configuration, supported precision, training domain or level of theory, dispersion status, element scope, license caveat, and citation/link.

Update `docs/source/developer_guide/add_models.rst` when the change introduces a new wrapper family, new registry field, altered dependency pattern, or precision behavior not already documented. Update `docs/source/developer_guide/levels_of_theory.rst` only when adding or redefining a level-of-theory label.

## Validate before handoff

Run the smallest relevant set first, then broaden:

1. YAML/config parsing and `ml_peg list models`.
2. Registry routing and missing-extra behavior.
3. Real backend smoke test for supported properties.
4. Low/high precision test, including repeat construction and state leakage.
5. Element probe and app coverage resolution.
6. D3 behavior where applicable.
7. `uv lock --check`, focused tests, Ruff, and pre-commit checks.
8. A representative benchmark smoke test if hardware and model access allow it. Include `--run-mock --models <model>` unless the user excludes mock outputs.

Report the exact model/checkpoint, package version, license restriction, precision actually observed, supported-element basis, D3 decision, commands run, and anything not exercised because of hardware, credentials, download size, or license gating.

Do not mark the work complete if the registry merely loads. A robust model addition must make truthful metadata and survive at least one real calculation through the same path benchmarks use.
