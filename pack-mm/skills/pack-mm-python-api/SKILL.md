---
name: pack-mm-python-api
description: >-
  Programmatic Python API for ddmms/pack-mm (pack_mm.core.core): calling pack_molecules with ASE Atoms
  objects, in-memory multi-species packing pipelines, custom logging, and helper utilities
  (load_molecule, optimize_geometry, run_md_nve, setup_file_logger). Use when scripting packing workflows
  in Python or Jupyter notebooks.
---

# pack-mm: Python API & Programmatic Workflows

`pack_mm.core.core` exposes `pack_molecules(...)` and lower-level packing/relaxation helpers for direct use in Python scripts and Jupyter notebooks.

---

## 1. Core Function: `pack_molecules(...)`

```python
from pack_mm.core.core import pack_molecules, setup_file_logger

logger = setup_file_logger("pack.log")

energy, atoms = pack_molecules(
    system="UiO-66.cif",          # File path, ASE Atoms object, or None (empty box)
    molecule="H2O",               # ASE molecule name or path to structure file
    nmols=10,                     # Number of molecules to insert
    arch="mace_mp",               # janus-core MLIP architecture
    model="medium-omat-0",        # Model name or local checkpoint path
    head=None,                    # Optional multi-head MLIP head
    dispersion=False,             # Add D3 dispersion
    device="cuda",                # "cpu" or "cuda"
    where="sphere",               # anywhere | sphere | box | cylinderX/Y/Z | ellipsoid
    center=(10.0, 10.0, 10.0),    # Note: tuple (x, y, z) and US spelling `center`
    radius=5.0,
    seed=2025,
    temperature=300.0,
    ntries=50,
    threshold=0.92,
    geometry=True,                # Defaults to False in Python API (True in CLI!)
    fmax=0.1,
    out_path="outputs",
    every=-1,
    insert_strategy="mc",         # "mc" or "hmc"
    relax_strategy="geometry_optimisation",  # "geometry_optimisation" or "md"
    md_steps=10,
    md_timestep=1.0,
    md_temperature=100.0,
    logger=logger,
)
```

**Return value**: `(energy_final: float, csys: ase.Atoms)` — the final potential energy (eV) and the packed ASE `Atoms` object.

---

## 2. Chaining Multi-Species Packing with ASE `Atoms`

Pass an `ase.Atoms` object directly to `system=` to chain multiple guest species cleanly in Python:

```python
from pathlib import Path
from ase.build import bulk
from pack_mm.core.core import pack_molecules

out = Path("packed_outputs")
out.mkdir(exist_ok=True)

# 1. Start from an in-memory ASE structure (or empty box via system=None, cell_a/b/c)
host = bulk("NaCl", "rocksalt", a=5.64, cubic=True).repeat((3, 3, 3))

# 2. Pack species 1 (no final opt yet)
_, step1_atoms = pack_molecules(
    system=host,
    molecule="H2O",
    nmols=5,
    where="anywhere",
    model="small-0b2",
    device="cuda",
    threshold=0.5,
    geometry=False,
    out_path=str(out),
)

# 3. Pack species 2 into the resulting Atoms object and relax at the end
final_energy, final_atoms = pack_molecules(
    system=step1_atoms,
    molecule="CO2",
    nmols=3,
    where="anywhere",
    model="small-0b2",
    device="cuda",
    threshold=0.5,
    geometry=True,
    fmax=0.05,
    out_path=str(out),
)
```

---

## 3. Useful Helper Functions in `pack_mm.core.core`

- `load_molecule(molecule: str) -> Atoms`: Tries `ase.build.molecule(molecule)` first, falls back to `ase.io.read(molecule)`.
- `optimize_geometry(struct, device, arch, model, fmax, out_path=".", opt_cell=False, dispersion=False) -> tuple[float, Atoms]`: Runs `janus_core.calculations.geom_opt.GeomOpt` with optional hydrostatic cell strain (`opt_cell=True`).
- `run_md_nve(struct, temp=100.0, steps=10, timestep=1.0, arch="", model="", dispersion=False, device="") -> Atoms`: Runs short microcanonical MD via `janus_core.calculations.md.NVE`.
- `setup_file_logger(log_file="pack-mm.log", log_level=logging.INFO) -> logging.Logger`: Creates a timestamped file logger.

See [pack_workflow.py](https://github.com/ddmms/ddmms-ai-skills/blob/main/pack-mm/skills/pack-mm-python-api/examples/pack_workflow.py) for a complete runnable script.
