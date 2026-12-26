# R2.6: S(g1) traced from the paired ARC-MOF source rows

Written by `revision/scripts/v3_sg1_trace.py`. Counts only; no source rows are stored.

Pairs are matched on structure name, temperature, `p(g0)` and `p(g1)`. `q` is the uptake in mmol/g of
the gas named; the test `(q_own / q_other) / (p_own / p_other)` uses the partial pressures in the files.
Tolerances are relative; the source values are rounded to about four significant figures.

## Files

| Task | Gas | Rows | Structures | Rows per structure | Conditions | `p/bar` is | S(g1) zero / missing / infinite |
|---|---|---:|---:|---|---:|---|---|
| post_comb_vsa | CO2 | 559,220 | 279,610 | 2: 279610 | 2 | `g0` | 378 / 0 / 0 |
| post_comb_vsa | N2 | 559,220 | 279,610 | 2: 279610 | 2 | `g1` | 0 / 378 / 0 |
| pre_comb_4040 | CO2 | 559,095 | 279,610 | 1: 125; 2: 279485 | 2 | `g0` | 283 / 0 / 0 |
| pre_comb_4040 | H2 | 559,095 | 279,610 | 1: 125; 2: 279485 | 2 | `g1` | 0 / 283 / 0 |
| landfill | CO2 | 559,220 | 279,610 | 2: 279610 | 2 | `g0` | 679 / 0 / 0 |
| landfill | CH4 | 559,220 | 279,610 | 2: 279610 | 2 | `g1` | 0 / 679 / 0 |
| methane_purification | CO2 | 559,219 | 279,610 | 1: 1; 2: 279609 | 2 | `g0` | 503 / 0 / 0 |
| methane_purification | CH4 | 559,219 | 279,610 | 1: 1; 2: 279609 | 2 | `g1` | 0 / 503 / 0 |

## Pairing

| Task | Paired rows | Only in first file | Only in second file |
|---|---:|---:|---:|
| post_comb_vsa | 559,220 | 0 | 0 |
| pre_comb_4040 | 559,095 | 0 | 0 |
| landfill | 559,220 | 0 | 0 |
| methane_purification | 559,219 | 0 | 0 |

## Definition and direction (tolerance 1 %)

| Task | Condition p(g0) / p(g1) bar | S_a x S_b = 1 | S_a = (q_a/q_b)/(p_a/p_b) | S_a = (q_b/q_a)/(p_b/p_a) | S_b = (q_b/q_a)/(p_b/p_a) | S_a with fugacities |
|---|---|---|---|---|---|---|
| post_comb_vsa (CO2/N2) | 0.015 / 0.075 | 279,385 of 279,385 (100.00 %) | 4,541 of 279,385 (1.63 %) | 57 of 279,385 (0.02 %) | 4,538 of 279,385 (1.62 %) | 4,525 of 279,385 (1.62 %) |
| post_comb_vsa (CO2/N2) | 0.15 / 0.75 | 279,457 of 279,457 (100.00 %) | 61,129 of 279,457 (21.87 %) | 3 of 279,457 (0.00 %) | 61,153 of 279,457 (21.88 %) | 59,689 of 279,457 (21.36 %) |
| pre_comb_4040 (CO2/H2) | 0.4 / 0.6 | 279,434 of 279,435 (100.00 %) | 91,935 of 279,435 (32.90 %) | 20 of 279,435 (0.01 %) | 91,949 of 279,435 (32.91 %) | 87,845 of 279,435 (31.44 %) |
| pre_comb_4040 (CO2/H2) | 16 / 24 | 279,376 of 279,377 (100.00 %) | 151,445 of 279,377 (54.21 %) | 1 of 279,377 (0.00 %) | 152,907 of 279,377 (54.73 %) | 21 of 279,377 (0.01 %) |
| landfill (CO2/CH4) | 0.26 / 0.01 | 279,150 of 279,153 (100.00 %) | 24,901 of 279,152 (8.92 %) | 1,076 of 279,153 (0.39 %) | 24,889 of 279,153 (8.92 %) | 24,812 of 279,152 (8.89 %) |
| landfill (CO2/CH4) | 3.2 / 4.4 | 279,375 of 279,388 (100.00 %) | 231,529 of 279,388 (82.87 %) | 6 of 279,388 (0.00 %) | 231,904 of 279,388 (83.00 %) | 57,724 of 279,388 (20.66 %) |
| methane_purification (CO2/CH4) | 0.1 / 0.9 | 279,312 of 279,328 (99.99 %) | 85,469 of 279,328 (30.60 %) | 0 of 279,328 (0.00 %) | 85,540 of 279,328 (30.62 %) | 85,798 of 279,328 (30.72 %) |
| methane_purification (CO2/CH4) | 1 / 9 | 279,378 of 279,388 (100.00 %) | 262,354 of 279,387 (93.90 %) | 1 of 279,388 (0.00 %) | 262,632 of 279,388 (94.00 %) | 9,461 of 279,387 (3.39 %) |

Gas a is the first gas of the task (CO2) and b the second; the Files table shows which of `p(g0)` and `p(g1)`
each file's own pressure equals. Column 4 tests S(g1) of file a as
selectivity of a over b; column 5 as selectivity of b over a; column 6 S(g1) of file b as selectivity of b over a.
Other tolerances and the quantiles of the relative differences are in `sg1_pairs.csv`.

## Agreement within the reported uncertainty

Share of rows where S(g1) of file a differs from `(q_a/q_b)/(p_a/p_b)` by at most twice its reported
uncertainty `S(g1)_err` (rows with a reported uncertainty only):

| Task | Condition p(g0) / p(g1) bar | Within 2 x S(g1)_err | Within 5 % |
|---|---|---|---|
| post_comb_vsa (CO2/N2) | 0.015 / 0.075 | 277,605 of 277,634 (99.99 %) | 7,051 of 279,385 (2.52 %) |
| post_comb_vsa (CO2/N2) | 0.15 / 0.75 | 257,628 of 257,670 (99.98 %) | 80,726 of 279,457 (28.89 %) |
| pre_comb_4040 (CO2/H2) | 0.4 / 0.6 | 248,259 of 248,404 (99.94 %) | 113,686 of 279,435 (40.68 %) |
| pre_comb_4040 (CO2/H2) | 16 / 24 | 278,603 of 278,610 (100.00 %) | 276,788 of 279,377 (99.07 %) |
| landfill (CO2/CH4) | 0.26 / 0.01 | 268,183 of 268,328 (99.95 %) | 35,204 of 279,152 (12.61 %) |
| landfill (CO2/CH4) | 3.2 / 4.4 | 234,193 of 234,221 (99.99 %) | 271,696 of 279,388 (97.25 %) |
| methane_purification (CO2/CH4) | 0.1 / 0.9 | 240,583 of 240,636 (99.98 %) | 122,332 of 279,328 (43.80 %) |
| methane_purification (CO2/CH4) | 1 / 9 | 257,728 of 257,756 (99.99 %) | 278,052 of 279,387 (99.52 %) |

## Zero and undefined values

How S(g1) is recorded when an uptake is zero (all tasks and conditions together):

| Uptake a | Uptake b | S(g1) in file a | S(g1) in file b | Rows |
|---|---|---|---|---:|
| positive | zero | positive | positive | 2 |
| positive | zero | zero | missing | 440 |
| zero | positive | zero | missing | 686 |
| zero | zero | zero | missing | 717 |

Per task and condition: `sg1_undefined.csv` (rows where everything is positive and finite are left out).

## First row per structure

The historical join keeps the first row of each structure. Number of structures whose first row has each
condition:

| Task | Gas | Scope | p(g0) / p(g1) bar | Structures | Of |
|---|---|---|---|---:|---:|
| post_comb_vsa | CO2 | first 120,000 rows | 0.015 / 0.075 | 60,000 | 60,000 |
| post_comb_vsa | CO2 | whole file | 0.015 / 0.075 | 279,610 | 279,610 |
| post_comb_vsa | N2 | first 120,000 rows | 0.015 / 0.075 | 60,000 | 60,000 |
| post_comb_vsa | N2 | whole file | 0.015 / 0.075 | 279,610 | 279,610 |
| pre_comb_4040 | CO2 | first 120,000 rows | 0.4 / 0.6 | 60,013 | 60,013 |
| pre_comb_4040 | CO2 | whole file | 0.4 / 0.6 | 279,610 | 279,610 |
| pre_comb_4040 | H2 | first 120,000 rows | 0.4 / 0.6 | 60,013 | 60,013 |
| pre_comb_4040 | H2 | whole file | 0.4 / 0.6 | 279,610 | 279,610 |
| landfill | CO2 | first 120,000 rows | 0.26 / 0.01 | 60,000 | 60,000 |
| landfill | CO2 | whole file | 0.26 / 0.01 | 279,610 | 279,610 |
| landfill | CH4 | first 120,000 rows | 0.26 / 0.01 | 60,000 | 60,000 |
| landfill | CH4 | whole file | 0.26 / 0.01 | 279,610 | 279,610 |
| methane_purification | CO2 | first 120,000 rows | 0.1 / 0.9 | 60,000 | 60,000 |
| methane_purification | CO2 | whole file | 0.1 / 0.9 | 279,609 | 279,610 |
| methane_purification | CO2 | whole file | 1 / 9 | 1 | 279,610 |
| methane_purification | CH4 | first 120,000 rows | 0.1 / 0.9 | 60,000 | 60,000 |
| methane_purification | CH4 | whole file | 0.1 / 0.9 | 279,609 | 279,610 |
| methane_purification | CH4 | whole file | 1 / 9 | 1 | 279,610 |

## Files in this folder

- `sg1_files.csv`: one row per source file.
- `sg1_conditions.csv`: rows and medians per file and condition.
- `sg1_pairs.csv`: every test, per task and condition, at relative tolerances of 0.1 %, 1 % and 5 %.
- `sg1_undefined.csv`: zero, missing and infinite cases.
- `sg1_first_row_kept.csv`: the condition of the first row per structure.
