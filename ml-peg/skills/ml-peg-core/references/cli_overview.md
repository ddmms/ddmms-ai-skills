# `ml_peg` CLI Overview

Entry point: `ml_peg` (`ml_peg.cli.cli:app`, Typer CLI).

## Global Options

- `--version`: Print ML-PEG version and exit.

## Subcommands

### `ml_peg calc`
Run benchmark calculations via `pytest` (`CALCS_ROOT/<category>/<test>/calc_*.py`). Accepts extra pass-through `pytest` arguments (e.g. `-m fast`, `--durations=0`).

| Option | Default | Description |
| :--- | :--- | :--- |
| `--models` | `None` (all) | Comma-separated model names from `models.yml` |
| `--models-file` | `models.yml` | Path to custom model definitions YAML |
| `--category` | `*` | Benchmark category |
| `--test` | `*` | Benchmark name |
| `--framework` | `*` | Filter by framework ID from `ml_peg/app/utils/frameworks.yml` |
| `--run-mock` / `--no-run-mock` | `True` | Run `MockCalculator` alongside models |
| `--mock-only` / `--no-mock-only` | `False` | Run only `MockCalculator` with no models |
| `--run-slow` / `--no-run-slow` | `False` | Include `@pytest.mark.slow` tests |
| `--run-very-slow` / `--no-run-very-slow` | `False` | Include `@pytest.mark.very_slow` tests |
| `--run-multi-day` / `--no-run-multi-day` | `False` | Include `@pytest.mark.multi_day` tests |
| `--verbose` / `--no-verbose` | `True` | Pass `-s -vvv -rs` to `pytest` |

### `ml_peg analyse`
Run benchmark analysis via `pytest` (`ANALYSIS_ROOT/<category>/<test>/analyse_*.py`).

| Option | Default | Description |
| :--- | :--- | :--- |
| `--models` | `None` (all) | Comma-separated model names |
| `--models-file` | `models.yml` | Path to custom model definitions YAML |
| `--category` | `*` | Benchmark category |
| `--test` | `*` | Benchmark name |
| `--framework` | `*` | Filter by framework ID |
| `--update` / `--no-update` | `False` | Merge results into existing tables/plots, preserving unanalysed models |
| `--verbose` / `--no-verbose` | `True` | Pass `-s -vvv -rs` to `pytest` |

### `ml_peg app`
Launch the interactive Dash web application.

| Option | Default | Description |
| :--- | :--- | :--- |
| `--models` | `None` (all) | Comma-separated models to build interactive callbacks for |
| `--models-file` | `models.yml` | Path to custom model definitions YAML |
| `--category` | `*` | Category to build app for |
| `--test` | `*` | Benchmark to build app for |
| `--port` | `8050` | Port to serve the Dash app on |
| `--debug` / `--no-debug` | `True` | Enable Dash debug mode |

### `ml_peg list`
- `ml_peg list calcs [--category <cat>]`
- `ml_peg list analysis [--category <cat>]`
- `ml_peg list app [--category <cat>]`
- `ml_peg list models [--models-file <path>]`

### `ml_peg download` & `ml_peg upload`
Sync benchmark inputs or app data with S3 (default bucket `ml-peg-data`, endpoint `https://s3.echo.stfc.ac.uk`).

- `ml_peg download --key <s3-key> --filename <local-path> [--bucket ml-peg-data] [--endpoint https://s3.echo.stfc.ac.uk] [--credentials <path>]`
- `ml_peg upload --key <s3-key> --filename <local-path> --credentials <path> [--bucket ml-peg-data] [--endpoint https://s3.echo.stfc.ac.uk] [--acl public-read]`
