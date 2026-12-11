---
name: ml-peg-core
description: >-
  Core guide for ddmms/ml-peg (ML Performance and Extrapolation Guide): 3-stage benchmarking architecture
  (calcs, analysis, Dash app), uv installation with conflicting MLIP extras, ml_peg CLI subcommands,
  STFC Echo S3 data sync, Docker/Podman deployment, and Context7 live documentation (/ddmms/ml-peg).
  Use this skill when setting up ML-PEG, navigating the repository, or choosing the right ML-PEG workflow.
---

# ML-PEG: Foundation & Architecture

**ML-PEG** (*ML Performance and Extrapolation Guide*, [`ddmms/ml-peg`](https://github.com/ddmms/ml-peg), live guide at [`https://ml-peg.stfc.ac.uk`](https://ml-peg.stfc.ac.uk)) is a benchmarking framework and interactive Dash web application for evaluating Machine Learning Interatomic Potentials (MLIPs) across 95+ benchmarks in 22 chemical and materials categories.

## 3-Stage Architecture

1. **Calculations (`ml_peg/calcs/<category>/<benchmark>/calc_<benchmark>.py`)**:
   - Pytest-driven MLIP evaluations writing raw outputs (structures, trajectories, energies) to `outputs/<model>/`.
   - Accompanying `citations.yml` records implementers, contributors, and required scientific citations.
2. **Analysis (`ml_peg/analysis/<category>/<benchmark>/analyse_<benchmark>.py`)**:
   - Pytest-driven post-processing that reads raw outputs, computes metrics against `metrics.yml`, writes element metadata (`info.json`), and saves Plotly figure JSONs and score tables into `ml_peg/app/data/<category>/<benchmark>/`.
3. **Interactive App (`ml_peg/app/<category>/<benchmark>/app_<benchmark>.py`)**:
   - Dash application inheriting from `BaseApp` that loads pre-computed tables, plots, and `info.json` assets (never raw calculation outputs) with dynamic weight/threshold tuning, element filtering, and level-of-theory mismatch badges.

---

## Installation & Conflicting MLIP Extras

ML-PEG requires **Python 3.11–3.13** (`>=3.11,<3.14`) and recommends **`uv`**:

```bash
git clone https://github.com/ddmms/ml-peg
cd ml-peg
uv sync
source .venv/bin/activate
pre-commit install
pytest -v
```

Or install from PyPI: `pip install ml-peg`.

### Optional MLIP Backends

Because MLIP frameworks pin incompatible versions of PyTorch/TensorFlow/dependencies (declared in `[tool.uv].conflicts` in `pyproject.toml`), install **one backend family per environment** (plus `--extra d3` when D3 dispersion is needed):

| Backend Family | Install Command | Notes |
| :--- | :--- | :--- |
| **MACE** (`mace_mp`, `mace_off`, `mace_omol`, `mace_polar`) | `uv sync --extra mace --extra d3` | Conflicts with `dpa`, `uma`, `mattersim`, `sevenn`, `vivace` |
| **Orb** (`ORBCalculator`) | `uv sync --extra orb --extra d3` | Linux/macOS, Python `>=3.12` |
| **FairChem / UMA** (`FAIRChemCalculator`) | `uv sync --extra uma --extra d3` | Conflicts with `mace`, `dpa`, `tace`, `aimnet` |
| **DeePMD / DPA** (`DP`) | `uv sync --extra dpa --extra d3` | Conflicts with `mace`, `uma`, `upet`, `tace` |
| **UPET / PET-MAD** (`UPETCalculator`) | `uv sync --extra upet --extra d3` | Conflicts with `tace`, `dpa`, `aimnet` |
| **TACE** (`TACEAseCalc`) | `uv sync --extra tace` | Requires `torch>=2.13`; conflicts with `dpa`, `upet`, `uma` |
| **AIMNet2** (`AIMNet2ASE`) | `uv sync --group aimnet` | `uv` dependency group (git-pinned fix); conflicts with `upet`, `uma` |
| **GRACE** (`grace_fm`) | `uv sync --extra grace` | TensorPotential backend |
| **SevenNet** (`SevenNetCalculator`) | `uv sync --extra sevenn` | Conflicts with `mace` |
| **MatterSim** (`MatterSimCalculator`) | `uv sync --extra mattersim` | Python `>=3.12`; conflicts with `mace` |
| **CHGNet** | `uv sync --extra chgnet` | |
| **Vivace** (`MLFFCalculator`) | `uv sync --extra vivace` | Conflicts with `mace` |

---

## CLI Quick Reference

```bash
ml_peg --version
ml_peg list calcs [--category <cat>]
ml_peg list analysis [--category <cat>]
ml_peg list app [--category <cat>]
ml_peg list models [--models-file <path>]

ml_peg calc --category <cat> --test <name> --models <m1,m2>
ml_peg analyse --category <cat> --test <name> --models <m1,m2> [--update]
ml_peg app [--category <cat>] [--test <name>] [--port 8050]

# S3 data sync (default bucket: ml-peg-data @ https://s3.echo.stfc.ac.uk)
ml_peg download --key app/data/data.tar.gz --filename data.tar.gz
ml_peg upload --key inputs/<cat>/<bench>/<file>.zip --filename <file>.zip --credentials credentials.json
```

---

## Docker / Podman App Deployment

```bash
# Download live app data into ml_peg/app/data/
ml_peg download --key app/data/data.tar.gz --filename data.tar.gz

# Build and run container (or use podman)
docker build -t ml-peg-app -f containers/Dockerfile .
docker run --volume ./ml_peg/app/data:/app/ml_peg/app/data --publish 8050:8050 ml-peg-app

# Or via Docker Compose
docker compose -f containers/compose.yml up -d
```

---

## Live Documentation & Skill Sync

- **Official Docs**: [`https://ddmms.github.io/ml-peg/`](https://ddmms.github.io/ml-peg/)
- **Repository**: [`https://github.com/ddmms/ml-peg`](https://github.com/ddmms/ml-peg)
- **Live Guide**: [`https://ml-peg.stfc.ac.uk`](https://ml-peg.stfc.ac.uk)
- **Context7 MCP Library ID**: `/ddmms/ml-peg` (related: `/basf/mlipx`, `/stfc/janus-core`)
- **Update Skills**: `./ml-peg/update.sh --check` or `./ml-peg/update.sh`

See [cli_overview.md](https://github.com/ddmms/ddmms-ai-skills/blob/main/ml-peg/skills/ml-peg-core/references/cli_overview.md) and [benchmarks_catalog.md](https://github.com/ddmms/ddmms-ai-skills/blob/main/ml-peg/skills/ml-peg-core/references/benchmarks_catalog.md) for complete CLI options and the full catalog of categories and benchmarks.
