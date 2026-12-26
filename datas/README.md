# RFOTO-ABC result data

This folder follows the SHDMS-ABC `datas/` convention and stores manuscript-ready
experimental data.

## Folder contents

| Path | Contents |
|---|---|
| `4-1.xlsx` ... `4-18.xlsx` | Curated single-sheet tables corresponding to the manuscript experiments. `4-18.xlsx` stores the advanced multi-algorithm comparison summary. |
| `raw_tables/` | Original CSV versions of the curated manuscript tables. |
| `raw_results/` | Raw experiment CSV/JSON outputs, including main comparison, convergence, reliability stress, scalability, ablation, sensitivity, dynamic, OOD, statistical, and enhanced diagnostic experiments. |
| `result_workbooks/` | Excel conversions of all raw CSV result files. |
| `DATA_DICTIONARY.md` | Mapping from manuscript tables to raw results and field-level definitions. |

All Excel workbooks contain a single worksheet named `Sheet1`.

## Recommended use in a manuscript/reviewer package

1. Use `4-*.xlsx` for direct table verification.
2. Use `raw_tables/*.csv` when the journal requests non-proprietary tabular
   formats.
3. Use `raw_results/*` for recomputing aggregates, ranks, and plots.
4. Use `result_workbooks/*` for reviewers who prefer Excel but need raw rows.

## Advanced multi-algorithm comparison

The new `exp423_advanced_algorithm_*` files compare RFOTO-ABC with Standard-ABC,
GA, PSO, DE, Gbest-ABC, MeABC, JADE, LSHADE-lite, CMAES-lite, and GWO. The
manuscript-ready table is `4-18.xlsx`; the matching figure is
`../images/png/Fig4-17_Advanced_Algorithm_Comparison.png`.
