# Sampling frame for the independent chemistry validation (R1.2, R2.1)

Written by `revision/scripts/chem_sampling_frame.py` from `trust_flags.csv` of the run named in the commit message.
Counts only; no identifiers or row content. The frame is the row-level chemistry-trust table: 277,276 rows, 139,397 distinct identifiers.

Metal classes group `metal_family_primary` (the first metal the rules detect) by block of the periodic table.
The allocation examples are for discussion only; the protocol fixes the strata, totals and weights.

## Rows by resource and trust regime

| Resource | Trust regime | Rows | Distinct IDs |
|---|---|---:|---:|
| CSD-derived context | uncertain_unobservable | 25,285 | 24,077 |
| CoRE MOF 2024 | validated_not_observable | 28,132 | 24,825 |
| MOSAEC-DB | flagged_or_inconsistent | 13,555 | 13,327 |
| MOSAEC-DB | validated_not_observable | 184,621 | 78,388 |
| Other/unknown | uncertain_unobservable | 5,311 | 4,148 |
| QMOF | uncertain_observable | 18,670 | 6,847 |
| QMOF | uncertain_unobservable | 1,702 | 280 |

## Charge-balance status and metal class by resource

**charge_balance_status**

| Resource | neutral_or_balanced | nonzero_charge_uncertain | not_observable |
|---|---:|---:|---:|
| CSD-derived context | 0 | 0 | 25,285 |
| CoRE MOF 2024 | 0 | 0 | 28,132 |
| MOSAEC-DB | 110,460 | 13,555 | 74,161 |
| Other/unknown | 0 | 0 | 5,311 |
| QMOF | 0 | 0 | 20,372 |

**metal_class**

| Resource | alkali | alkaline_earth | lanthanide | main_group | not_observable | transition_3d | transition_4d | transition_5d |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CSD-derived context | 0 | 0 | 0 | 0 | 25,285 | 0 | 0 | 0 |
| CoRE MOF 2024 | 3 | 81 | 204 | 271 | 21,896 | 4,427 | 1,226 | 24 |
| MOSAEC-DB | 11,879 | 6,758 | 3,736 | 8,141 | 20,674 | 106,680 | 36,878 | 3,430 |
| Other/unknown | 158 | 234 | 196 | 210 | 749 | 2,953 | 792 | 19 |
| QMOF | 877 | 707 | 181 | 1,658 | 1,702 | 10,399 | 4,339 | 509 |

## Number of metals detected per row

| Resource | 0 | 1 | 2 | 3+ |
|---|---:|---:|---:|---:|
| CSD-derived context | 25,285 | 0 | 0 | 0 |
| CoRE MOF 2024 | 21,896 | 5,887 | 342 | 7 |
| MOSAEC-DB | 20,674 | 158,891 | 18,039 | 572 |
| Other/unknown | 749 | 4,034 | 490 | 38 |
| QMOF | 1,702 | 17,774 | 883 | 13 |

## Evidence observable per row (share of rows)

| Resource | Rows | formula_observable | metal_observable | oxidation_state_observable | charge_observable | curation_observable |
|---|---:|---:|---:|---:|---:|---:|
| CSD-derived context | 25,285 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| CoRE MOF 2024 | 28,132 | 0.015 | 0.222 | 0.000 | 0.000 | 0.616 |
| MOSAEC-DB | 198,176 | 1.000 | 0.896 | 0.000 | 0.626 | 0.000 |
| Other/unknown | 5,311 | 0.000 | 0.859 | 0.000 | 0.000 | 0.000 |
| QMOF | 20,372 | 1.000 | 0.916 | 0.000 | 0.000 | 0.000 |

## Identifiers shared between resources

| Resources containing the identifier | Distinct IDs |
|---|---:|
| 1 | 126,938 |
| 2 | 12,423 |
| 3+ | 36 |

## Allocation examples (resource x trust regime)

Proportional allocation follows the frame; capped-equal gives each stratum the same number up to its size, with the design weight frame rows / sampled rows.

| Total | Resource | Trust regime | Frame rows | Proportional | Capped equal | Weight |
|---:|---|---|---:|---:|---:|---:|
| 150 | CSD-derived context | uncertain_unobservable | 25,285 | 14 | 22 | 1,149.32 |
| 150 | CoRE MOF 2024 | validated_not_observable | 28,132 | 15 | 22 | 1,278.73 |
| 150 | MOSAEC-DB | flagged_or_inconsistent | 13,555 | 7 | 22 | 616.14 |
| 150 | MOSAEC-DB | validated_not_observable | 184,621 | 100 | 21 | 8,791.48 |
| 150 | Other/unknown | uncertain_unobservable | 5,311 | 3 | 21 | 252.9 |
| 150 | QMOF | uncertain_observable | 18,670 | 10 | 21 | 889.05 |
| 150 | QMOF | uncertain_unobservable | 1,702 | 1 | 21 | 81.05 |
| 300 | CSD-derived context | uncertain_unobservable | 25,285 | 27 | 43 | 588.02 |
| 300 | CoRE MOF 2024 | validated_not_observable | 28,132 | 30 | 43 | 654.23 |
| 300 | MOSAEC-DB | flagged_or_inconsistent | 13,555 | 15 | 43 | 315.23 |
| 300 | MOSAEC-DB | validated_not_observable | 184,621 | 200 | 43 | 4,293.51 |
| 300 | Other/unknown | uncertain_unobservable | 5,311 | 6 | 43 | 123.51 |
| 300 | QMOF | uncertain_observable | 18,670 | 20 | 43 | 434.19 |
| 300 | QMOF | uncertain_unobservable | 1,702 | 2 | 42 | 40.52 |
