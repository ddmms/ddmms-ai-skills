# pack-mm Rules for Agents

## Execution Guidelines

1. **Environment**: Run `packmm` in the `janus` environment (`micromamba run -n janus packmm ...`) or via `uv` (Python `>=3.11`, `janus-core[mace]>=0.9.8`).
2. **Device**: Pass `--device cuda` (or `device="cuda"`) for non-trivial systems when a GPU is available; default is `cpu`.
3. **Parameter Spelling & Defaults**: CLI uses `--centre "x,y,z"` and `geometry=True`; Python `pack_molecules()` uses `center=(x, y, z)` and `geometry=False`.
4. **Reproducibility & Convergence**: Set `--seed`, check `pack-mm.log` for acceptance energies, and tune `--threshold` (e.g. `0.5`) or `--every` / `--insert-strategy hmc` if insertions stall.
5. **Upstream Docs**: [pack-mm Docs](https://ddmms.github.io/pack-mm/) | [pack-mm GitHub](https://github.com/ddmms/pack-mm).
