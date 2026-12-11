# `packmm` CLI Options Reference (v0.2.2)

Entry point: `packmm` (`pack_mm.cli.packmm:app`). Also accepts `--config <file.yaml>` via `typer-config`.

## Enum Choices

- **`InsertionMethod`**: `anywhere`, `sphere`, `box`, `cylinderZ`, `cylinderY`, `cylinderX`, `ellipsoid`
- **`InsertionStrategy`**: `mc`, `hmc`
- **`RelaxStrategy`**: `geometry_optimisation`, `md`

## Options

| Flag | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--system` | `str | None` | `None` | The original box in which you want to add particles. If not provided, an empty box will be created. |
| `--molecule` | `str` | `'H2O'` | Name of the molecule to be processed, ASE-recognizable or ASE-readable file. |
| `--nmols` | `int` | `-1` | Target number of molecules to insert. |
| `--ntries` | `int` | `50` | Maximum number of attempts to insert each molecule. |
| `--every` | `int` | `-1` | Run MD-NVE or Geometry optimisation everyth insertion. |
| `--seed` | `int` | `2025` | Random seed for reproducibility. |
| `--md-steps` | `int` | `10` | Number of steps to run MD. |
| `--md-timestep` | `float` | `1.0` | Timestep for MD integration, in fs. |
| `--where` | `InsertionMethod` | `InsertionMethod.ANYWHERE` | Where to insert the molecule. Choices: 'anywhere', 'sphere', 'box', 'cylinderZ', 'cylinderY', 'cylinderX', 'ellipsoid'. |
| `--insert-strategy` | `InsertionStrategy` | `InsertionStrategy.MC` | How to insert a new molecule. Choices: 'mc', 'hmc', |
| `--relax-strategy` | `RelaxStrategy` | `RelaxStrategy.GEOMETRY_OPTIMISATION` | How to relax the system to get more favourable structures. Choices: 'geometry_optimisation', 'md', |
| `--centre` | `str | None` | `None` | Centre of the insertion zone, coordinates in Å, e.g., '5.0, 5.0, 5.0'. |
| `--radius` | `float | None` | `None` | Radius of the sphere or cylinder in Å, depending on the insertion volume. |
| `--height` | `float | None` | `None` | Height of the cylinder in Å. |
| `--a` | `float | None` | `None` | Side of the box or semi-axis of the ellipsoid, in Å, depends on the insertion method. |
| `--b` | `float | None` | `None` | Side of the box or semi-axis of the ellipsoid, in Å, depends on the insertion method. |
| `--c` | `float | None` | `None` | Side of the box or semi-axis of the ellipsoid, in Å, depends on the insertion method. |
| `--device` | `str` | `'cpu'` | Device to run calculations on (e.g., 'cpu' or 'cuda'). |
| `--model` | `str` | `'medium-omat-0'` | ML model to use. |
| `--dispersion` | `bool` | `False` | Include a dispersion correction. |
| `--arch` | `str` | `'mace_mp'` | MLIP architecture to use. |
| `--head` | `str` | `None` | Head to use for the MLIP model. |
| `--temperature` | `float` | `300.0` | Temperature for the Monte Carlo acceptance rule. |
| `--md-temperature` | `float` | `100.0` | Temperature for the Molecular dynamics relaxation. |
| `--cell-a` | `float` | `20.0` | Side of the empty box along the x-axis in Å. |
| `--cell-b` | `float` | `20.0` | Side of the empty box along the y-axis in Å. |
| `--cell-c` | `float` | `20.0` | Side of the empty box along the z-axis in Å. |
| `--fmax` | `float` | `0.1` | force tollerance for optimisation if needed. |
| `--threshold` | `float` | `0.92` | percentage of the single molecule energy above which the acceptance energy difference must be considered for acceptance. |
| `--geometry` | `bool` | `True` | Perform geometry optimization at the end. |
| `--out-path` | `str` | `'.'` | path to save various outputs. |
| `--log` | `str` | `'pack-mm.log'` | file to save logs. |
