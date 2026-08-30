# Release checklist

## Completed in this prepared deposit

- [x] Fresh repository layout; the project tree was not copied wholesale.
- [x] No dataset file included.
- [x] No per-record or per-seed-record prediction output included.
- [x] No notebook files included.
- [x] Surveillance/deployment-estimate outputs excluded.
- [x] Virtual-antibiogram T4 excluded.
- [x] Superseded `99_ARCHIVE/` excluded.
- [x] Anything under project directories 02_, 05_, 06_ excluded.
- [x] Absolute project paths removed from public code/config.
- [x] Dependencies pinned; Python and CatBoost versions documented.
- [x] Five evaluation seeds and resample counts moved to `config/modelling_config.json`.
- [x] `run_modelling.sh` and Windows `run_modelling.bat` provided.
- [x] `data/README.md` and schema documentation provided with no records.
- [x] Aggregate T1-T3 and S1-S3 included.
- [x] W3 model-family summary tables and selection memo included.
- [x] MIT code licence and documentation-licence notice included.

## Must still be completed before public release

- [ ] Confirm with the institution that the code can be released under MIT and documentation/tables under CC BY 4.0.
- [ ] Complete all authors, ORCIDs and affiliations in `CITATION.cff`.
- [ ] Create a **new** private GitHub repository from this prepared directory.
- [ ] Run the full pipeline from that clean checkout in the reported Python environment against the governed local analytic dataset and compare regenerated aggregate tables with `outputs/reference/`.
- [ ] Confirm with `git log --all --stat` / repository history that no restricted file was ever committed. If any was, recreate the repository.
- [ ] Enable the GitHub repository in Zenodo **before** tagging the release.
- [ ] Create release `v1.0.0` (or agreed version).
- [ ] Complete Zenodo record metadata: title, full authors, ORCID, affiliations, description, keywords, related manuscript identifier when available.
- [ ] Add the Zenodo **concept DOI** to `CITATION.cff` and the manuscript.
- [ ] Perform one final file-list/privacy review immediately before publishing.

A published Zenodo record cannot be deleted; it can only be superseded.
