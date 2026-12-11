"""Example programmatic pack-mm workflow using the Python API."""

from __future__ import annotations

from pathlib import Path

from ase.io import write
from pack_mm.core.core import pack_molecules, setup_file_logger


def main() -> None:
    """Pack a small liquid water box and relax the final configuration."""
    out_dir = Path("water_box_out")
    out_dir.mkdir(parents=True, exist_ok=True)
    logger = setup_file_logger(str(out_dir / "pack-mm.log"))

    energy, atoms = pack_molecules(
        system=None,
        molecule="H2O",
        nmols=10,
        where="anywhere",
        cell_a=10.0,
        cell_b=10.0,
        cell_c=10.0,
        arch="mace_mp",
        model="small-0b2",
        device="cpu",  # Switch to "cuda" on GPU
        seed=2025,
        temperature=300.0,
        threshold=0.92,
        geometry=True,
        fmax=0.1,
        out_path=str(out_dir),
        logger=logger,
    )

    write(out_dir / "water_final.extxyz", atoms)
    print(f"Packed {len(atoms)} atoms; final energy = {energy:.4f} eV")


if __name__ == "__main__":
    main()
