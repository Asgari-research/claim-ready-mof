# Proposed manuscript and response text (8 December 2026)

Drafts for Shayan and Natalia to edit and merge into manuscript V7, the SI and the response to reviewers.
They describe only results that exist on this branch. Reviewer comments are referred to by their IDs in
`revision/reviewer_matrix.md`; align each response with the exact wording of the comment before use.

| File | Proposed place | Content |
|---|---|---|
| `main_text_additions.tex` | Methods, Data and code availability, Limitations | Two paragraphs on the reproduction and on the corrected file classification; availability statement; one limitations paragraph |
| `SI_reproducibility.tex` | New SI section | Inputs, rerun protocol, comparison method, results by table, attribution of every difference, determinism check |
| `SI_chemical_audit.tex` | New SI section | Historical path rules, install-folder effect, corrected rule, effect on labels and on every chemistry table |
| `response_to_reviewers_draft.md` | Response letter | Draft responses for E1, R1.2, R2.1, R3.1 and R3.4, and the status of the remaining items |

LaTeX notes: the files use `booktabs` and `siunitx`-free plain numbers, and labels prefixed `sec:SI-repro`,
`tab:SI-repro`, `sec:SI-chem` and `tab:SI-chem`. Cross-references to the main text are written as
`[main text, Section X]` placeholders where the V7 numbering is not yet known.
