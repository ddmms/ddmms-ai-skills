# `ddmms-ai-skills` — AI Skills & Rules for Atomistic Simulation

A curated collection of modular **AI skills**, **execution rules**, **reference documentation**, and **upstream sync scripts** for atomistic modelling and materials science workflows, designed for AI coding agents such as **Google Antigravity** (Antigravity IDE, Antigravity 2.0, or `agy` CLI).

Repository: [`https://github.com/ddmms/ddmms-ai-skills`](https://github.com/ddmms/ddmms-ai-skills)

---

## Included Skill Groups

| Group | Skills | Upstream Project | Purpose |
| :--- | :---: | :--- | :--- |
| **[`janus-core`](./janus-core/README.md)** | 10 | [`stfc/janus-core`](https://github.com/stfc/janus-core) | MLIP atomistic simulations (singlepoint, geometry optimization, MD, EOS/elasticity, phonons, NEB, descriptors, MLIP training, trajectory analysis), execution rules, and `structure_inspector.py`. |
| **[`aiida-mlip`](./aiida-mlip/README.md)** | 8 | [`stfc/aiida-mlip`](https://github.com/stfc/aiida-mlip) | Provenance-tracked AiiDA workflows and calculation jobs (`mlip.sp`, `mlip.opt`, `mlip.md`, `mlip.ph`, `mlip.descriptors`, `mlip.train`) and high-throughput `aiida-workgraph` pipelines. |
| **[`atomisticskills`](./atomisticskills/README.md)** | 6 | [`learningmatter-mit/AtomisticSkills`](https://github.com/learningmatter-mit/AtomisticSkills) | 133 modular skills, 9 multi-stage research workflows, and 11 MCP servers spanning materials discovery, molecular chemistry, drug discovery, and ML foundation models (arXiv:2605.24002). |
| **[`ml-peg`](./ml-peg/README.md)** | 5 | [`ddmms/ml-peg`](https://github.com/ddmms/ml-peg) | ML Performance and Extrapolation Guide: running MLIP benchmark suites (95+ benchmarks across 22 categories), model registry (`models.yml`), authoring new benchmarks, scoring/normalisation, and Dash UI testing. |
| **[`pack-mm`](./pack-mm/README.md)** | 3 | [`ddmms/pack-mm`](https://github.com/ddmms/pack-mm) | MLIP-driven Monte Carlo & Hybrid Monte Carlo molecular packing on top of `janus-core` (MOF pores, zeolite channels, solvated surfaces, bulk liquids, interstitials, CLI & Python API). |

---

## Skill Group Details

### 1. `janus-core` ([README](./janus-core/README.md))

Grounded in STFC [`janus-core`](https://github.com/stfc/janus-core) (docs: [`https://stfc.github.io/janus-core/`](https://stfc.github.io/janus-core/)):

- **10 Modular Skills**:
  - `/janus-core` — Foundation guide, MLIP architecture selection (`mace_mp`, `mace_off`, `sevennet`, `chgnet`, `nequip`, `deepmd`, `orb`, `mattersim`, `upet`, `fairchem`), compute devices (`cpu`, `cuda`, `mps`, `xpu`), YAML workflows, and live docs.
  - `/janus-singlepoint` — Static single-point energy, forces, stress tensors, and Hessians.
  - `/janus-geomopt` — Atomic coordinate and unit cell relaxation (`FrechetCellFilter`, external pressure).
  - `/janus-md` — NVE, NVT, and NPT molecular dynamics, temperature ramps, and PLUMED metadynamics.
  - `/janus-eos-elasticity` — Equation of state ($E-V$ fitting, bulk modulus) and 6×6 elasticity stiffness tensor ($C_{ij}$, VRH moduli).
  - `/janus-phonons` — Phonon band structures, DOS/PDOS, and vibrational thermodynamics via Phonopy.
  - `/janus-neb` — Nudged Elastic Band with Climbing Image (CI-NEB), IDPP interpolation, and activation barriers.
  - `/janus-descriptors` — MLIP invariant representation extraction.
  - `/janus-train-mlip` — MACE model training, fine-tuning, and HDF5 preprocessing.
  - `/janus-analysis` — MD trajectory observables (RDF $g(r)$, VAF/VACF, MSD, diffusion coefficients).
- **Rules & Tools**: `janus-core/rules/janus-rules.md`, `janus-core/rules/AGENTS.md`, and `janus-core/tools/structure_inspector.py`.

### 2. `aiida-mlip` ([README](./aiida-mlip/README.md))

Grounded in STFC [`aiida-mlip`](https://github.com/stfc/aiida-mlip) (docs: [`https://stfc.github.io/aiida-mlip/`](https://stfc.github.io/aiida-mlip/)):

- **8 Modular Skills**:
  - `/aiida-mlip-core` — AiiDA profile setup (`verdi presto`), code registration (`janus@localhost`), `ModelData`, `JanusConfigfile`, and entry points.
  - `/aiida-mlip-singlepoint` — Static calculation job (`mlip.sp`).
  - `/aiida-mlip-geomopt` — Geometry optimization and cell relaxation job (`mlip.opt`).
  - `/aiida-mlip-md` — Molecular dynamics simulation job (`mlip.md`).
  - `/aiida-mlip-phonons` — Phonon calculation job (`mlip.ph`).
  - `/aiida-mlip-descriptors` — Invariant feature extraction job (`mlip.descriptors`).
  - `/aiida-mlip-train` — MACE model training and fine-tuning job (`mlip.train`).
  - `/aiida-mlip-workflows` — High-throughput workgraphs with `aiida-workgraph` (`build_ht_calc`).
- **Rules**: `aiida-mlip/rules/aiida-mlip-rules.md` and `aiida-mlip/rules/AGENTS.md`.

### 3. `atomisticskills` ([README](./atomisticskills/README.md))

Grounded in MIT Learning Matter Lab [`AtomisticSkills`](https://github.com/learningmatter-mit/AtomisticSkills) (docs: [`https://learningmatter-mit.github.io/AtomisticSkills/`](https://learningmatter-mit.github.io/AtomisticSkills/), paper: arXiv:2605.24002):

- **6 Domain Entrypoint Skills**:
  - `/atomisticskills-core` — Framework architecture, MCP server configuration, environment launcher (`venv/run`), and the 133-skill directory.
  - `/atomisticskills-materials` — Materials discovery, crystal elasticity, phonons, VASP DFT via atomate2, CALPHAD, Pourbaix diagrams, XRD, and synthesis (57 skills).
  - `/atomisticskills-chemistry` — Conformer search, ORCA DFT, transition states, IRC, reaction kinetics, and MOF gas sorption (25 skills).
  - `/atomisticskills-drug-discovery` — Cavity detection, AutoDock Vina docking, OpenMM MD, MM/PBSA free energies, and ADMET profiling (19 skills).
  - `/atomisticskills-ml` — Foundation MLIP selection, fine-tuning, generative crystal diffusion (MatterGen, DiffCSP, ADIT), and uncertainty (16 skills).
  - `/atomisticskills-workflows` — Autonomous multi-stage research campaigns (9 workflows).
- **Rules**: `atomisticskills/rules/research-standards.md`, `coding-standards.md`, `mcp-environments.md`, `workflow-standards.md`, and `AGENTS.md`.

### 4. `ml-peg` ([README](./ml-peg/README.md))

Grounded in [`ddmms/ml-peg`](https://github.com/ddmms/ml-peg) (docs: [`https://ddmms.github.io/ml-peg/`](https://ddmms.github.io/ml-peg/), live guide: [`https://ml-peg.stfc.ac.uk`](https://ml-peg.stfc.ac.uk)):

- **5 Modular Skills**:
  - `/ml-peg-core` — 3-stage architecture (`calcs` → `analysis` → `app`), `uv` installation with conflicting MLIP extras, `ml_peg` CLI overview, S3 data sync, Docker/Podman deployment, and Context7 (`/ddmms/ml-peg`).
  - `/ml-peg-run` — Running calculations (`ml_peg calc`), speed markers (`fast`–`multi_day`), runtime profiling, `MockCalculator`/`MockErrorCalculator` validation, incremental `ml_peg analyse --update`, and launching `ml_peg app`.
  - `/ml-peg-models` — Registering and validating MLIPs in `models.yml` / `--models-file`, `dispersion_kwargs`, `overwrite_dtype`, element coverage, adding new model families, and `[tool.uv].conflicts`.
  - `/ml-peg-add-benchmark` — End-to-end benchmark authoring: `metrics.yml`, `citations.yml`, `calc_*.py`, `analyse_*.py` (`@build_table`, `@plot_parity`, element filtering, `--update`), and `app_*.py` (`BaseApp`, framework tags).
  - `/ml-peg-scoring-app` — 5-level scoring hierarchy, linear threshold normalisation, level-of-theory flags, framework credit tags (`frameworks.yml`), and Playwright UI / scoring contract testing.
- **Rules**: `ml-peg/rules/ml-peg-rules.md` and `ml-peg/rules/AGENTS.md`.

### 5. `pack-mm` ([README](./pack-mm/README.md))

Grounded in [`ddmms/pack-mm`](https://github.com/ddmms/pack-mm) (docs: [`https://ddmms.github.io/pack-mm/`](https://ddmms.github.io/pack-mm/)):

- **3 Modular Skills**:
  - `/pack-mm-core` — Foundation guide, MLIP-driven MC/HMC packing on `janus-core`, installation, GPU/CPU execution, MLIP selection (`--arch`, `--model`, `--head`, `--dispersion`), YAML `--config` workflows, and CLI vs Python API differences.
  - `/pack-mm-packing` — Spatial insertion zones (`anywhere`, `sphere`, `box`, `cylinderX`/`Y`/`Z`, `ellipsoid`), recipes for MOFs, zeolites, surfaces, liquids, interstitials, multi-species sequential packing, and MC/HMC relaxation tuning.
  - `/pack-mm-python-api` — Programmatic `pack_mm.core.core` workflows (`pack_molecules` with ASE `Atoms`, in-memory multi-species chaining, logging, and helper utilities).
- **Rules**: `pack-mm/rules/pack-mm-rules.md` and `pack-mm/rules/AGENTS.md`.

---

## Quick Start

Clone the repository and copy (or symlink) the desired skill groups and rules into your project's `.agents/` directory, or point an Antigravity agent at `https://github.com/ddmms/ddmms-ai-skills`:

```bash
git clone https://github.com/ddmms/ddmms-ai-skills.git
```

For example, to install a skill group into a target project:

```bash
# Copy skills into .agents/skills/
cp -r ddmms-ai-skills/janus-core/skills/* <project>/.agents/skills/
cp -r ddmms-ai-skills/aiida-mlip/skills/* <project>/.agents/skills/
cp -r ddmms-ai-skills/atomisticskills/skills/* <project>/.agents/skills/
cp -r ddmms-ai-skills/ml-peg/skills/* <project>/.agents/skills/
cp -r ddmms-ai-skills/pack-mm/skills/* <project>/.agents/skills/

# Copy execution rules into .agents/rules/
cp ddmms-ai-skills/janus-core/rules/janus-rules.md <project>/.agents/rules/
cp ddmms-ai-skills/aiida-mlip/rules/aiida-mlip-rules.md <project>/.agents/rules/
cp ddmms-ai-skills/ml-peg/rules/ml-peg-rules.md <project>/.agents/rules/
cp ddmms-ai-skills/pack-mm/rules/pack-mm-rules.md <project>/.agents/rules/
```

---

## Keeping Skills Synchronized with Upstream

Each skill group includes a self-contained updater script to check or pull updates from its upstream GitHub repository and documentation:

```bash
# Check for upstream updates without modifying files
./janus-core/update.sh --check
./aiida-mlip/update.sh --check
./atomisticskills/update.sh --check
./ml-peg/update.sh --check
./pack-mm/update.sh --check

# Apply upstream updates
./janus-core/update.sh
./aiida-mlip/update.sh
./atomisticskills/update.sh
./ml-peg/update.sh
./pack-mm/update.sh
```

---

## Repository Structure

```text
ddmms-ai-skills/
├── README.md
├── janus-core/
│   ├── README.md
│   ├── plugin.json
│   ├── VERSION
│   ├── update.sh
│   ├── rules/
│   ├── scripts/
│   ├── tools/
│   │   └── structure_inspector.py
│   └── skills/
│       ├── janus-core/
│       ├── janus-singlepoint/
│       ├── janus-geomopt/
│       ├── janus-md/
│       ├── janus-eos-elasticity/
│       ├── janus-phonons/
│       ├── janus-neb/
│       ├── janus-descriptors/
│       ├── janus-train-mlip/
│       └── janus-analysis/
├── aiida-mlip/
│   ├── README.md
│   ├── plugin.json
│   ├── VERSION
│   ├── update.sh
│   ├── rules/
│   ├── scripts/
│   └── skills/
│       ├── aiida-mlip-core/
│       ├── aiida-mlip-singlepoint/
│       ├── aiida-mlip-geomopt/
│       ├── aiida-mlip-md/
│       ├── aiida-mlip-phonons/
│       ├── aiida-mlip-descriptors/
│       ├── aiida-mlip-train/
│       └── aiida-mlip-workflows/
└── atomisticskills/
    ├── README.md
    ├── plugin.json
    ├── VERSION
    ├── update.sh
    ├── rules/
    ├── scripts/
    └── skills/
        ├── atomisticskills-core/
        ├── atomisticskills-materials/
        ├── atomisticskills-chemistry/
        ├── atomisticskills-drug-discovery/
        ├── atomisticskills-ml/
        └── atomisticskills-workflows/
└── ml-peg/
    ├── README.md
    ├── plugin.json
    ├── VERSION
    ├── update.sh
    ├── rules/
    ├── scripts/
    └── skills/
        ├── ml-peg-core/
        ├── ml-peg-run/
        ├── ml-peg-models/
        ├── ml-peg-add-benchmark/
        └── ml-peg-scoring-app/
└── pack-mm/
    ├── README.md
    ├── plugin.json
    ├── VERSION
    ├── update.sh
    ├── rules/
    ├── scripts/
    └── skills/
        ├── pack-mm-core/
        ├── pack-mm-packing/
        └── pack-mm-python-api/
```
