---
name: pack-mm-core
description: >-
  Core guide for ddmms/pack-mm (packmm): MLIP-driven Monte Carlo and Hybrid Monte Carlo molecular
  packing on top of janus-core, installation, GPU/CPU execution, MLIP model/architecture selection,
  YAML --config workflows, output files, and CLI vs Python API differences.
  Use when installing pack-mm or choosing how to build initial atomistic configurations.
---

# pack-mm: Foundation & Configuration

**`pack-mm`** ([`ddmms/pack-mm`](https://github.com/ddmms/pack-mm), docs: [`https://ddmms.github.io/pack-mm/`](https://ddmms.github.io/pack-mm/)) builds realistic initial atomistic and molecular configurations (liquids, solvated surfaces, guest-loaded MOFs/zeolites, interstitials) using **Machine-Learned Interatomic Potentials (MLIPs)** via [`janus-core`](https://github.com/stfc/janus-core) combined with Monte Carlo (MC), Hybrid Monte Carlo (HMC), and geometry/MD relaxation.

---

## Installation

Requires Python `>=3.11` (installs `janus-core[mace]>=0.9.8`, `typer`, `typer-config`):

```bash
# From PyPI
uv pip install pack-mm
# or: python3 -m pip install pack-mm

# Latest from GitHub
uv pip install git+https://github.com/ddmms/pack-mm.git
```

---

## How `pack-mm` Works

For each molecule `1..nmols`:
1. Loads the guest molecule via ASE's `ase.build.molecule(name)` (e.g. `H2O`, `CO2`, `CH4`, `H2`) or reads any ASE-supported structure file (e.g. `Ethanol.xyz`).
2. Proposes a random position inside the chosen spatial region (`--where`) and a random 3D Euler rotation.
3. Evaluates the trial structure with the MLIP calculator (running short NVE MD first if `--insert-strategy hmc`).
4. Accepts the insertion if both:
   - `abs(dE / E_mol) > threshold` (default `0.92`)
   - Metropolis rule `u <= exp(-dE / (kB * temperature))` (default `300.0 K`)
5. Writes an intermediate CIF checkpoint `<out_path>/<sysname><i><mol_stem>.cif` after every accepted molecule.
6. If `--ntries` attempts fail (or periodically via `--every`), runs `save_the_day` (`--relax-strategy geometry_optimisation` or `md`) to relax the system before continuing.
7. Optionally runs a final cell + geometry optimisation (`--geometry` / `--no-geometry`) and saves `<sysname><nmols><mol_stem>-opt.cif`.

---

## MLIP & Hardware Options

| Option | Default | Notes |
| :--- | :--- | :--- |
| `--arch` | `mace_mp` | Any `janus-core` MLIP architecture (`mace_mp`, `mace_off`, `sevennet`, `chgnet`, etc.) |
| `--model` | `medium-omat-0` | Model alias or local checkpoint path (e.g. `small-0b2`, `medium-omat-0`) |
| `--head` | `None` | Multi-head MLIP head name (forwarded to `choose_calculator`) |
| `--dispersion` / `--no-dispersion` | `False` | Add D3 dispersion correction |
| `--device` | `cpu` | Use `cuda` on GPUs for faster packing of large systems |

---

## YAML Config Workflows (`--config`)

Because `packmm` uses `typer-config`, any CLI option can be stored in a YAML file and passed with `--config`:

```bash
packmm --config mofs.yaml
```

CLI flags override values in the YAML file. Note that YAML keys match CLI option names (e.g. `cell-a: 10.0`, `nmols: 10`, `centre: 10,10,10`).

---

## CLI vs Python API Differences

- **Centre parameter**: CLI uses `--centre "x,y,z"` (string, all values `>= 0`); Python `pack_molecules()` uses `center=(x, y, z)` (tuple of floats).
- **Final optimisation default**: CLI defaults to `--geometry` (`True`); Python `pack_molecules()` defaults to `geometry=False`.
- **Logging**: CLI always writes to `--log pack-mm.log`; Python API prints to stdout unless a `logger` from `setup_file_logger(...)` is passed.

---

## References & Sync

- [cli_options.md](https://github.com/ddmms/ddmms-ai-skills/blob/main/pack-mm/skills/pack-mm-core/references/cli_options.md) — Complete auto-synced CLI reference.
- [Official Documentation](https://ddmms.github.io/pack-mm/) | [GitHub Repository](https://github.com/ddmms/pack-mm)
- Keep skills updated: `./pack-mm/update.sh --check` or `./pack-mm/update.sh`
