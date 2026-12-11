# pack-mm Multi-Agent Execution Rules

When using `ddmms/pack-mm` (`packmm`) to construct atomistic or molecular systems:

1. **Python Environment**:
   - `pack-mm` requires Python `>=3.11` and depends on `janus-core[mace]>=0.9.8`.
   - Run in the `janus` micromamba environment (`micromamba run -n janus packmm ...`) or via `uv` (`uv pip install pack-mm` / `uv run packmm ...`).

2. **Hardware Acceleration**:
   - `packmm` defaults to `--device cpu`. For porous frameworks (MOFs, zeolites), slabs, or >10 molecules, pass `--device cuda` (CLI) or `device="cuda"` (Python API) whenever a GPU is available.

3. **CLI vs Python API Conventions**:
   - CLI uses `--centre "x,y,z"` (comma-separated string, all coordinates `>= 0`) and defaults to `--geometry` (`True`, runs final cell+geometry optimisation).
   - Python API `pack_molecules(...)` uses `center=(x, y, z)` (3-tuple of floats) and defaults to `geometry=False`.
   - Always pass `--nmols <N>` with `N > 0` (`--nmols -1` exits immediately with `"nothing to do"`).

4. **Acceptance & Stability**:
   - Insertions are accepted when `abs(de / emol) > threshold` (default `0.92`) and `u <= exp(-de / (kB * temperature))`.
   - For dense hosts, interstitials, or tight pores where default acceptance stalls, lower `--threshold` (e.g. `0.5`), increase `--ntries`, or enable periodic relaxation (`--every N` with `--relax-strategy geometry_optimisation` or `md`).
   - Always set `--seed` for reproducible packing configurations.

5. **Output Verification**:
   - Inspect generated CIF files (`<out_path>/<sysname><i><mol>.cif` and `*-opt.cif`) for atom overlaps and cell integrity before launching downstream MD or DFT simulations.

6. **Upstream References**:
   - [pack-mm Documentation](https://ddmms.github.io/pack-mm/) | [pack-mm Repository](https://github.com/ddmms/pack-mm)
