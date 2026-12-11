"""Minimal ML-PEG benchmark calculation and analysis skeleton."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from warnings import warn

from ase.io import read, write
import numpy as np
import pytest

from ml_peg.analysis.utils.decorators import build_table, plot_parity
from ml_peg.analysis.utils.utils import get_struct_info, load_metrics_config, mae
from ml_peg.app import APP_ROOT
from ml_peg.calcs import CALCS_ROOT
from ml_peg.calcs.utils.utils import download_s3_data
from ml_peg.models import current_models
from ml_peg.models.get_models import get_model_names, load_models

# =============================================================================
# 1. Calculation: ml_peg/calcs/<category>/<benchmark>/calc_<benchmark>.py
# =============================================================================

CALC_MODELS = load_models(current_models)
CALC_OUT_PATH = Path(__file__).parent / "outputs"


@pytest.mark.fast
@pytest.mark.parametrize("mlip", CALC_MODELS.items())
def test_example_calc(mlip: tuple[str, Any]) -> None:
    """Run static energy evaluation for each MLIP model."""
    model_name, model = mlip
    calc = model.get_calculator(precision="high")

    data_path = (
        download_s3_data(
            key="inputs/<category>/<benchmark>/<benchmark>.zip",
            filename="<benchmark>.zip",
        )
        / "<benchmark>"
    )
    structs = read(data_path / "structs.xyz", index=":")

    for atoms in structs:
        atoms.info.setdefault("charge", 0)
        atoms.info.setdefault("spin", 1)
        atoms.calc = calc
        try:
            atoms.info["pred_energy"] = atoms.get_potential_energy()
        except Exception as exc:
            warn(f"Error calculating {model_name}: {exc}", stacklevel=2)
            atoms.info["pred_energy"] = np.nan

    write_dir = CALC_OUT_PATH / model_name
    write_dir.mkdir(parents=True, exist_ok=True)
    write(write_dir / "structs.extxyz", structs)


# =============================================================================
# 2. Analysis: ml_peg/analysis/<category>/<benchmark>/analyse_<benchmark>.py
# =============================================================================

ANALYSE_MODELS = get_model_names(current_models)
CALC_PATH = CALCS_ROOT / "<category>" / "<benchmark>" / "outputs"
OUT_PATH = APP_ROOT / "data" / "<category>" / "<benchmark>"
METRICS_CONFIG_PATH = Path(__file__).parent / "metrics.yml"
DEFAULT_THRESHOLDS, DEFAULT_TOOLTIPS, DEFAULT_WEIGHTS = load_metrics_config(
    METRICS_CONFIG_PATH
)

INFO = get_struct_info(
    calc_path=CALC_PATH,
    glob_pattern="structs.extxyz",
    index=":",
    write_info=True,
    info_keys=["label"],
    write_structs=True,
    out_path=OUT_PATH,
    include_filenames=True,
)


@pytest.fixture
@plot_parity(
    filename=OUT_PATH / "figure_energies.json",
    title="Relative energies",
    x_label="Predicted energy / eV",
    y_label="Reference energy / eV",
    hoverdata={"Labels": INFO["label"]},
)
def energies() -> dict[str, list[float]]:
    """Collect reference and predicted energies for all models."""
    results: dict[str, list[float]] = {"ref": []} | {m: [] for m in ANALYSE_MODELS}
    for model_name in ANALYSE_MODELS:
        output_file = CALC_PATH / model_name / "structs.extxyz"
        if not output_file.exists():
            continue
        structs = read(output_file, index=":")
        results[model_name] = [s.info.get("pred_energy", np.nan) for s in structs]
        if not results["ref"]:
            results["ref"] = [s.info["ref_energy"] for s in structs]

    for model_name in ANALYSE_MODELS:
        if not results[model_name]:
            results[model_name] = [np.nan] * len(results["ref"])
    return results


@pytest.fixture
@build_table(
    filename=OUT_PATH / "example_metrics_table.json",
    metric_tooltips=DEFAULT_TOOLTIPS,
    thresholds=DEFAULT_THRESHOLDS,
    weights=DEFAULT_WEIGHTS,
)
def metrics(energies: dict[str, list[float]]) -> dict[str, dict[str, float]]:
    """Compute MAE table across models."""
    return {
        "MAE": {
            model_name: mae(energies["ref"], energies[model_name])
            for model_name in ANALYSE_MODELS
        }
    }


def test_example_analysis(metrics: dict[str, dict[str, float]]) -> None:
    """Trigger analysis fixtures via pytest."""
    return
