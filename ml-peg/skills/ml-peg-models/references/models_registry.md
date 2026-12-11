# ML-PEG Models Registry (v0.7.0)

Total: **39 registered models** across **14 calculator classes** in `ml_peg/models/models.yml`.

| Calculator Class | Module | Count | Models (Level of Theory) |
| :--- | :--- | :---: | :--- |
| `AIMNet2ASE` | `aimnet.calculators` | 2 | `aimnet2` (ωB97M/def2-TZVPP), `aimnet2-2025` (B97-3c) |
| `DP` | `deepmd.calculator` | 4 | `dpa-3p3-1M-omat` (PBE), `dpa-4-nano-omat` (PBE), `dpa-4-neo-omat` (PBE), `dpa-4-plus-omat` (PBE) |
| `FAIRChemCalculator` | `fairchem.core` | 5 | `uma-s-1p1-omat` (PBE), `uma-m-1p1-omat` (PBE), `uma-s-1p1-omol` (ωB97M-V/def2-TZVPD), `uma-s-1p2-omol` (ωB97M-V/def2-TZVPD), `uma-m-1p1-omol` (ωB97M-V/def2-TZVPD) |
| `MLFFCalculator` | `simpoly.vivace.calculator` | 1 | `Vivace` (r2SCAN+D3) |
| `MatterSimCalculator` | `mattersim.forcefield` | 2 | `mattersim-5M` (PBE), `mattersim-1M` (PBE) |
| `ORBCalculator` | `orb_models.forcefield.inference.calculator` | 3 | `orb-v3-consv-inf-omat` (PBE), `orb-v3-direct-inf-omat` (PBE), `orb-v3-consv-omol` (ωB97M-V/def2-TZVPD) |
| `SevenNetCalculator` | `sevenn.calculator` | 1 | `sevennet-omni-mpa` (PBE) |
| `TACEAseCalc` | `tace.interface.ase` | 3 | `tace-oam-7m` (PBE), `tece-oam-rra-1p0` (PBE), `tace-oam-l` (PBE) |
| `UPETCalculator` | `upet.calculator` | 3 | `pet-mad` (PBEsol), `pet-mad-s-1p5` (r2SCAN), `pet-oam-xl` (PBE) |
| `grace_fm` | `tensorpotential.calculator` | 2 | `grace-2l-omat` (PBE), `grace-2l-smax-omat-medium` (PBE) |
| `mace_mp` | `mace.calculators` | 7 | `mace-mp-0a` (PBE), `mace-mp-0b3` (PBE), `mace-mpa-0` (PBE), `mace-omat-0` (PBE), `mace-matpes-r2scan` (r2SCAN), `mace-mh-1-omat` (PBE), `mace-mh-1-omol` (ωB97M-V/def2-TZVPD) |
| `mace_off` | `mace.calculators` | 2 | `mace-off-23-L` (ωB97M-D3(BJ)/def2-TZVPPD), `mace-off-24-M` (ωB97M-D3(BJ)/def2-TZVPPD) |
| `mace_omol` | `mace.calculators` | 1 | `mace-omol` (ωB97M-V/def2-TZVPD) |
| `mace_polar` | `mace.calculators` | 3 | `mace-polar-1-s` (ωB97M-V), `mace-polar-1-m` (ωB97M-V), `mace-polar-1-l` (ωB97M-V) |
