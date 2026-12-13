# Draft responses (computational items), 8 December 2026

Reviewer IDs follow `revision/reviewer_matrix.md`. Align each response with the exact wording of the
comment, and replace section and table numbers in square brackets with the V7 numbers.

## E1 / R3.3 (reproducibility of the published analysis)

We thank the reviewer and editor for this request. We rebuilt the 509 input files from their public sources and reran the unchanged analysis code on a different operating system with the same package versions, seed and settings. A data manifest now records the source, size and checksum of every input, and 508 of the 509 files match the original exactly. Of the 30 figure-source tables, 23 reproduce exactly and 2 more agree to within one row of 509 and 43 of 60,000 values. The two remaining tables and three supplementary inventory tables depend on a private inventory of the original data archive, which could not be recovered. A repeat run with a different thread count gave identical results, which shows that the analysis is deterministic. The procedure, the results for every table and the attribution of each difference are given in the new Supplementary Section [repro], and the scripts and comparison reports are in the repository. [Executed public example of 100 to 200 MOFs: in preparation; to be added.]

## R1.2 (heuristic chemistry classification)

We agree that the file-level labels relied on substring tests of the file path, and we have audited and corrected them. The original tests searched the absolute path, so the labels depended on the install folder and on unrelated words such as "adsorption" and "collection". The corrected rules use only the path inside the data folder and match whole tokens, and they no longer treat the CoRE MOF NCR diagnostic files as ionic. We report the effect at three levels in the new Supplementary Section [chem]: 163 of 509 files change ionic context, all of them from ionic to not ionic; in the chemistry-trust table only the ionic-context flag changes, for 25,294 of 277,276 rows; and no charge-balance status, trust regime, table or figure changes. [Independent stratified validation of the corrected labels: protocol to be agreed with N. and S.; result to be added.]

## R2.1 [align with the comment]

[If the comment concerns the file-role and ionic-context labels, use the R1.2 response; add the per-resource counts with common denominators from Table [SI-chem-files] and `revision/audits/v2_file_audit/v2_summary_by_resource.csv`.]

## R3.1 (use of the free CSD MOF Collection and data provenance)

The publicly available CSD MOF Collection is now a newer release than the 6.01 version used in the study, so we obtained the historical 6.01 sheets and confirmed that their sizes, row counts and column statistics equal those reported in Supplementary Tables S1 to S3. With these sheets the rerun reproduces every table that depends on them. The new data manifest and fetch script document every input, and the availability statement explains that the CSD sheets are subject to the CSD licence and are not redistributed. [Compatibility of the newer public release: runs with the newer sheets changed only the CSD-derived rows; summary to be added if the reviewer asks for the newer release to be supported.]

## R3.4 (directory naming conventions and tests)

The original rules depended on folder names, which we have removed for the corrected analysis: the corrected rules read only the path inside the data folder, and tests check that the labels are the same under any install folder. The repository README now states the folder layout expected by the fetch script. [Folder READMEs and naming conventions for every directory: in progress.]

## Items in progress (no response text yet)

- R1.3, R1.5, R2.3, R2.4 (machine-learning validation): definitions of the holdout groups and grouping metadata to be agreed; experiments V4 to V6.
- R1.4, R2.2, R2.6 (identifiers, joins, adsorption conditions): S(g1), ARC-MOF and condition definitions needed; experiment V3.
- E1 / R3.3 executed public example and R3.2 folder READMEs.
