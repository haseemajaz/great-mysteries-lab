# Chemistry lane

Great Mysteries Lab, chemistry attack, started 26 December 2026.
Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI) was
used for literature search, code and computation. Errors are ours.

Public data, prediction and screening only. No chemical weapons, no
dual-use synthesis routes, no client data, no hazardous lab instructions.

## Files

- `yield_benchmark.py`: reaction yield benchmark harness. Ingests a CSV
  with reactants, reagents, product, yield and optional group. Removes
  exact duplicates, uses hashed reactant and reagent features, trains
  mean, ridge and bagged-forest baselines, and reports MAE with bootstrap
  confidence intervals on a random split and leave-one-group-out.
- `synthetic_reactions.csv`: clearly labelled synthetic demonstration
  data. No chemistry result is claimed from it.
- `benchmark_results.json`: harness output on the synthetic data.
- `synthesizability.py`: filter scorecard for predicted materials, with
  worked literature examples.
- `synthesizability_results.json`: scorecard output on those examples.
- `REPORT.md`: accounting, findings, failures and next 14-day steps.

## Run

```bash
python3 yield_benchmark.py --make-synthetic synthetic_reactions.csv
python3 yield_benchmark.py --csv your_reactions.csv --out results.json
python3 synthesizability.py --examples
python3 synthesizability.py --csv candidates.csv
```

Candidate CSV columns for the scorecard: name, p_disorder,
delta_h_minus_c_mev_per_atom, e_above_hull_mev_per_atom,
dynamically_stable, min_phonon_thz, databases_below_hull,
databases_total, route_suitable. Missing values are allowed and lower
the confidence flag instead of being invented.
