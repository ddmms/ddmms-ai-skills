# `ml-peg` — AI Skills & Rules Group for Antigravity

This directory contains a self-contained capability group of **AI Skills**, **Execution Rules**, **Reference Documentation**, and **Upstream Synchronizers** for [`ddmms/ml-peg`](https://github.com/ddmms/ml-peg) (*ML Performance and Extrapolation Guide*, version 0.7.0+, docs: [`https://ddmms.github.io/ml-peg/`](https://ddmms.github.io/ml-peg/)).

---

## What Is Included

### 1. Skills Group (`ml-peg/skills/`)

| Skill | Slash Command | Capabilities & Scope |
| :--- | :--- | :--- |
| **`ml-peg-core`** | `/ml-peg-core` | Foundation guide: 3-stage architecture (`calcs` → `analysis` → `app`), `uv` setup with conflicting MLIP extras, `ml_peg` CLI overview, S3 data sync, Docker/Podman, and Context7 (`/ddmms/ml-peg`). |
| **`ml-peg-run`** | `/ml-peg-run` | Running calculations (`ml_peg calc`), speed markers (`fast`–`multi_day`), runtime profiling, `MockCalculator`/`MockErrorCalculator` checks, analysis (`ml_peg analyse --update`), and launching `ml_peg app`. |
| **`ml-peg-models`** | `/ml-peg-models` | Registering and validating MLIPs in `models.yml` / `--models-file`, `dispersion_kwargs`, `overwrite_dtype`, element coverage, adding new model families (`GenericASECalc`/`SumCalc`/`load_models`), and `[tool.uv].conflicts`. |
| **`ml-peg-add-benchmark`** | `/ml-peg-add-benchmark` | End-to-end benchmark authoring: `metrics.yml`, `citations.yml`, `calc_*.py`, `analyse_*.py` (`@build_table`, `@plot_parity`, element filtering, `--update`), and `app_*.py` (`BaseApp`, framework tags). |
| **`ml-peg-scoring-app`** | `/ml-peg-scoring-app` | 5-level scoring hierarchy, linear threshold normalisation, level-of-theory flags, framework credit tags (`frameworks.yml`), and Playwright UI / scoring contract testing. |

### 2. Multi-Agent Execution Rules (`ml-peg/rules/`)

- `ml-peg-rules.md` / `AGENTS.md`: Enforces key ML-PEG conventions:
  - Python 3.11–3.13 with `uv` and isolated environments for conflicting MLIP extras.
  - Explicit `precision="high"` / `"low"`, integer `charge`/`spin`, per-system `NaN` error handling, and speed markers.
  - Exact canonical `level_of_theory` strings, quoted element symbols (e.g. `"No"`), and `info.json` element coverage.
  - Scoring and browser regression tests (`pytest tests/test_scoring_contract.py tests/app -q`).

### 3. Update Mechanism (`ml-peg/update.sh` and `ml-peg/scripts/update_skills.py`)

Synchronizes `VERSION`, `plugin.json`, `benchmarks_catalog.md`, and `models_registry.md` with:
- **Upstream GitHub Repository**: [`https://github.com/ddmms/ml-peg`](https://github.com/ddmms/ml-peg)
- **Official Documentation**: [`https://ddmms.github.io/ml-peg/`](https://ddmms.github.io/ml-peg/)

---

## How to Update Skills

```bash
# Check upstream for updates without modifying files:
./ml-peg/update.sh --check

# Apply updates from GitHub:
./ml-peg/update.sh

# Update from a local checkout:
./ml-peg/update.sh --repo /path/to/local/ml-peg
```
