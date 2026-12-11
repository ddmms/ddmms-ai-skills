# Canonical `level_of_theory` Strings

ML-PEG compares `level_of_theory` in `ml_peg/models/models.yml` and `ml_peg/analysis/<category>/<benchmark>/metrics.yml` using **exact case-sensitive string matching**.

## Rules

- Write standard DFT functionals and post-Hartree-Fock methods as published (e.g. `PBE`, `r2SCAN`, `CCSD(T)/CBS`).
- Append dispersion with `+` and no spaces (e.g. `PBE+D3`) **only** when the training/reference data itself included dispersion (do not append `+D3` for inference-time `add_d3_calculator`).
- Special values:
  - `Experimental` — experimental reference measurements.
  - `null` — no level-of-theory comparison (e.g. reference-free physicality checks); displays no warning badge.

## Warning Priority

When a model's `level_of_theory` does not match a benchmark metric's `level_of_theory`, the highest-priority warning icon is shown:
1. **DFT functional mismatch** (red)
2. **High-level theory mismatch** (amber)
3. **Experimental reference mismatch** (green)

## Registered Model Strings (`ml_peg/models/models.yml`)

- `B97-3c`
- `PBE`
- `PBEsol`
- `r2SCAN`
- `ωB97M/def2-TZVPP`
- `ωB97M-V`
- `ωB97M-V/def2-TZVPD`

## Registered Benchmark Strings (`metrics.yml`)

- `PBE`
- `r2SCAN`
- `r2SCAN-3c`
- `CCSD(T)`
- `CCSD(T)/CBS`
- `CCSD(T)-F12/cc-pVDZ-F12`
- `CCSDT(Q)/CBS`
- `DLPNO-CCSD(T)/CBS`
- `DLPNO-CCSD(T)/cc-pVTZ`
- `PNO-LCCSD(T)-F12/AVQZ`
- `DMC`
- `ph-AFQMC`
- `wb97md3 + 1b CCSD(T)`
- `Experimental`
- `null`
