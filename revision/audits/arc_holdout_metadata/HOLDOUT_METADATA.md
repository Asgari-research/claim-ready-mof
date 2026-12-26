# ARC-MOF metadata for chemical and structural holdouts (R1.5, R2.4)

Written by `revision/scripts/arc_holdout_metadata.py`. Structures are matched by name with `.cif` and the `_repeat`
suffix of the adsorption files removed.
Counts and label names only. Negative cluster IDs and the RAC-based metal label are interpretations to check
against the ARC-MOF documentation before any holdout uses them.

## Coverage

| File | Rows | Distinct structures | Duplicate names | Covers adsorption (post_comb_vsa_co2) | Covers descriptors (racs) |
|---|---:|---:|---:|---|---|
| topology | 264,225 | 264,225 | 0 | 264,225 of 279,610 | 256,351 of 472,571 |
| geo_clusters | 521,316 | 521,316 | 0 | 279,010 of 279,610 | 472,514 of 472,571 |
| flig_clusters | 472,571 | 472,571 | 0 | 268,876 of 279,610 | 472,571 of 472,571 |
| mc_clusters | 472,571 | 472,571 | 0 | 268,876 of 279,610 | 472,571 of 472,571 |
| func_clusters | 405,633 | 405,633 | 0 | 224,824 of 279,610 | 405,633 of 472,571 |
| mc_diverse_set | 20,000 | 20,000 | 0 | 12,886 of 279,610 | 20,000 of 472,571 |
| func_diverse_set | 149,999 | 149,999 | 0 | 85,995 of 279,610 | 149,999 of 472,571 |

## Groups

| File | Label | Groups | Largest | Median | Size 1 | 2-4 | 5-9 | 10-49 | 50-499 | 500+ | Other |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| topology | Crystalnet | 463 | 99,242 | 6 | 69 | 125 | 90 | 133 | 31 | 15 | missing 0 |
| topology | likely topology | 494 | 100,482 | 6 | 77 | 136 | 96 | 139 | 29 | 17 | missing 0 |
| topology | Crystalnet == likely topology | | | | | | | | | | agree 250,166, disagree 14,059 |
| geo_clusters | cluster_id | 127,353 | 169 | 3 | 0 | 110,884 | 14,991 | 986 | 492 | 0 | missing 0; negative ids 86,584 |
| flig_clusters | cluster_id | 127,914 | 1,075 | 2 | 0 | 117,306 | 9,443 | 863 | 289 | 13 | missing 0; negative ids 50,158 |
| mc_clusters | cluster_id | 3,779 | 69,639 | 3 | 0 | 2,398 | 575 | 544 | 194 | 68 | missing 0; negative ids 1,226 |
| func_clusters | cluster_id | 48,107 | 6,919 | 3 | 0 | 34,444 | 8,340 | 4,476 | 791 | 56 | missing 0; negative ids 14,816 |
| racs mc-Z-0-all | candidate metal (sqrt integer) | 52 | 176,871 | 95 | 3 | 1 | 7 | 12 | 16 | 13 | missing 0; zero or negative 0; non integer root 14,899 |

## Most common topologies

| Label | Topology | Structures |
|---|---|---:|
| Crystalnet | pcu | 99,242 |
| Crystalnet | fsc | 45,509 |
| Crystalnet | nbo | 44,109 |
| Crystalnet | pts | 37,214 |
| Crystalnet | rna | 14,764 |
| Crystalnet | dia | 3,868 |
| Crystalnet | tfzd | 2,980 |
| Crystalnet | sqc | 1,820 |
| Crystalnet | cds | 1,616 |
| Crystalnet | lvt | 1,348 |
| Crystalnet | tbo | 814 |
| Crystalnet | sta | 786 |
| Crystalnet | nou | 753 |
| Crystalnet | stw | 527 |
| Crystalnet | hxg | 509 |
| likely topology | pcu | 100,482 |
| likely topology | fsc | 45,494 |
| likely topology | nbo | 43,087 |
| likely topology | pts | 37,193 |
| likely topology | sra | 10,629 |
| likely topology | rna | 4,206 |
| likely topology | dia | 3,859 |
| likely topology | tfzd | 2,980 |
| likely topology | cds | 1,615 |
| likely topology | lvt | 1,330 |
| likely topology | sqc | 873 |
| likely topology | tbo | 813 |
| likely topology | bcu | 807 |
| likely topology | sta | 786 |
| likely topology | nou | 753 |

## Candidate metal from the RAC `mc-Z-0-all` (to verify)

| Metal | Structures |
|---|---:|
| Zn | 176,871 |
| Cu | 151,538 |
| Fe | 71,145 |
| V | 17,960 |
| Co | 13,334 |
| Cr | 5,478 |
| Al | 4,780 |
| Ni | 4,424 |
| Cd | 3,014 |
| Mn | 2,537 |
| Zr | 1,642 |
| Pd | 708 |
| Ti | 533 |
| La | 450 |
| Ce | 442 |
| Sm | 353 |
| Er | 296 |
| Nd | 230 |
| Tb | 226 |
| Eu | 224 |
| In | 191 |
| Dy | 167 |
| Gd | 158 |
| Mg | 143 |
| Pr | 124 |
