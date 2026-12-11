---
name: pack-mm-packing
description: >-
  Practical packing recipes and parameter tuning for ddmms/pack-mm: spatial insertion zones
  (anywhere, sphere, box, cylinderX/Y/Z, ellipsoid), MOF pores, zeolite channels, solvated surfaces,
  bulk liquids, metal interstitials, multi-species sequential packing, and MC/HMC relaxation tuning.
  Use when constructing specific atomistic geometries with packmm.
---

# pack-mm: Packing Zones, Recipes & MC/HMC Tuning

---

## 1. Spatial Insertion Zones (`--where`)

If `--centre` is omitted, it defaults to the box midpoint `(cell_a/2, cell_b/2, cell_c/2)`. All lengths are in Å.

| `--where` | Required / Relevant Geometry Flags | Default Fallback (if omitted) |
| :--- | :--- | :--- |
| `anywhere` | Uses full host cell (or `--cell-a`, `--cell-b`, `--cell-c` for empty box) | `20.0 × 20.0 × 20.0` Å |
| `sphere` | `--centre "x,y,z"`, `--radius R` | `min(cell) / 2` |
| `box` | `--centre "x,y,z"`, `--a`, `--b`, `--c` (full box side lengths) | `cell_a, cell_b, cell_c` |
| `cylinderZ` | `--centre "x,y,z"`, `--radius R`, `--height H` (axis along `z`) | `R = min(cell_x, cell_y)/2`, `H = cell_z/2` |
| `cylinderY` | `--centre "x,y,z"`, `--radius R`, `--height H` (axis along `y`) | `R = min(cell_x, cell_z)/2`, `H = cell_y/2` |
| `cylinderX` | `--centre "x,y,z"`, `--radius R`, `--height H` (axis along `x`) | `R = min(cell_y, cell_z)/2`, `H = cell_x/2` |
| `ellipsoid` | `--centre "x,y,z"`, `--a`, `--b`, `--c` (semi-axis lengths) | `cell_a/2, cell_b/2, cell_c/2` |

---

## 2. Common System Recipes

### Bulk Liquid Box (Empty Host)
```bash
packmm --molecule H2O --nmols 33 --where anywhere \
  --cell-a 10.0 --cell-b 10.0 --cell-c 10.0 \
  --model small-0b2 --device cuda
```

### MOF Spherical Pore Loading
```bash
packmm --system UiO-66.cif --molecule H2O --nmols 10 \
  --where sphere --centre 10.0,10.0,10.0 --radius 5.0 \
  --geometry --device cuda
```

### Zeolite Cylindrical Channel
```bash
packmm --system MFI.cif --molecule H2O --nmols 30 \
  --where cylinderY --centre 10.0,10.0,13.0 --radius 3.5 --height 19.0 \
  --no-geometry --device cuda
```

### Solvated Crystal Surface / Slab
```bash
packmm --system NaCl.cif --molecule H2O --nmols 30 \
  --where box --centre 8.5,8.5,16.0 --a 16.9 --b 16.9 --c 7.5 \
  --no-geometry --device cuda
```

### Interstitials in a Metal Supercell
```bash
packmm --system Pd-super.cif --molecule H2 --nmols 50 \
  --where anywhere --model small-0b2 --threshold 0.5 --device cuda
```

### Multi-Species Sequential Packing (e.g. MOF + Ethanol + Water)
Run `packmm` once per species, feeding the output CIF of step 1 as `--system` for step 2:
```bash
# Step 1: Insert 1 Ethanol from XYZ file into a spherical pocket
packmm --system Cu2L.cif --molecule Ethanol.xyz --nmols 1 \
  --where sphere --centre 5.18,8.15,25.25 --radius 1.0 \
  --model small-0b2 --geometry

# Step 2: Insert 10 H2O into an ellipsoid around the loaded MOF
packmm --system Cu2L+1Ethanol-opt.cif --molecule H2O --nmols 10 \
  --where ellipsoid --centre 5.18,8.15,25.25 --a 5.18 --b 8.15 --c 8.25 \
  --no-geometry --model small-0b2
```

---

## 3. Tuning MC, HMC & Relaxation Strategies

- **Standard Monte Carlo (`--insert-strategy mc`, default)**: Fast random translation + Euler rotation; best for open pores, liquids, and surfaces.
- **Hybrid Monte Carlo (`--insert-strategy hmc`)**: Runs short NVE MD (`--md-steps 10`, `--md-timestep 1.0` fs, `--md-temperature 100.0` K) on each trial insertion before the Metropolis check; helpful in crowded environments.
- **Periodic Relaxation (`--every N`)**: Runs `--relax-strategy geometry_optimisation` (or `md`) periodically during insertion attempts (default `-1` disables periodic relaxation; fallback relaxation still triggers after `--ntries` failed attempts).
- **Acceptance Threshold (`--threshold`)**: Default `0.92` requires `abs(dE / E_mol) > 0.92`. Lower to `0.5` when packing interstitials or tightly confined pores where `dE` differs strongly from the isolated molecule energy.
- **Reproducibility & Outputs**: Set `--seed <int>` (default `2025`), `--out-path <dir>`, and `--log <file>`.

See [mof_water.yaml](https://github.com/ddmms/ddmms-ai-skills/blob/main/pack-mm/skills/pack-mm-packing/examples/mof_water.yaml) for a ready-to-use YAML configuration file.
