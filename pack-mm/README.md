# `pack-mm` — AI Skills & Rules Group for Antigravity

This directory contains a self-contained capability group of **AI Skills**, **Execution Rules**, **Reference Documentation**, and **Upstream Synchronizers** for [`ddmms/pack-mm`](https://github.com/ddmms/pack-mm) (version 0.2.2+, docs: [`https://ddmms.github.io/pack-mm/`](https://ddmms.github.io/pack-mm/)).

---

## What Is Included

### 1. Skills Group (`pack-mm/skills/`)

| Skill | Slash Command | Capabilities & Scope |
| :--- | :--- | :--- |
| **`pack-mm-core`** | `/pack-mm-core` | Foundation guide: MLIP-driven MC/HMC molecular packing on `janus-core`, installation, GPU/CPU execution, MLIP selection (`--arch`, `--model`, `--head`, `--dispersion`), YAML `--config`, and CLI vs Python API differences. |
| **`pack-mm-packing`** | `/pack-mm-packing` | Spatial insertion zones (`anywhere`, `sphere`, `box`, `cylinderX`/`Y`/`Z`, `ellipsoid`), practical recipes (MOFs, zeolites, surfaces, liquids, interstitials, multi-species sequential packing), and MC/HMC/relaxation tuning. |
| **`pack-mm-python-api`** | `/pack-mm-python-api` | Programmatic `pack_mm.core.core` workflows: `pack_molecules(...)` with ASE `Atoms`, in-memory multi-species chaining, logging, and helper utilities (`load_molecule`, `optimize_geometry`, `run_md_nve`). |

### 2. Multi-Agent Execution Rules (`pack-mm/rules/`)

- `pack-mm-rules.md` / `AGENTS.md`: Enforces key execution guidelines (Python `>=3.11`, GPU `--device cuda` for large systems, CLI `--centre` vs Python `center` and `geometry` default differences, `--threshold`/`--seed` tuning, and output verification).

### 3. Update Mechanism (`pack-mm/update.sh` and `pack-mm/scripts/update_skills.py`)

Synchronizes `VERSION`, `plugin.json`, and `references/cli_options.md` with:
- **Upstream GitHub Repository**: [`https://github.com/ddmms/pack-mm`](https://github.com/ddmms/pack-mm)
- **Official Documentation**: [`https://ddmms.github.io/pack-mm/`](https://ddmms.github.io/pack-mm/)

---

## How to Update Skills

```bash
# Check upstream for updates without modifying files:
./pack-mm/update.sh --check

# Apply updates from GitHub:
./pack-mm/update.sh

# Update from a local checkout:
./pack-mm/update.sh --repo /path/to/local/pack-mm
```
