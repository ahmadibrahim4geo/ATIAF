# 0038 — Scientific audit baseline and reproduction

**2026-11-27 · PLAN-0021 r1 · BASELINE / PARTIAL.** This is phase 0 of the supplied scientific and technical audit plan. No scientific algorithm was changed in this phase. The working tree already contained extensive user work and local 1.0.6.dev0 changes; base `main` HEAD is `234dd61`. All prior outputs and source scenes remain untouched. Publication remains on hold.

## Intake and files changed

- Moved the supplied root plan to `Development_Plans/Active/PLAN-0021_ATIAF_Scientific_and_Technical_Audit_Remediation.md` before implementation. Original title and requirements remain intact. Original SHA-256: `296239903FEE01FAD0718C0B5B72A4FAB0642C0DCED8EAAB4EE4AA639474ECE7`. A byte-identical, reference-only snapshot is under `Development_Plans/Source_Archive/` with the same plan ID. Updated `Development_Plans/INDEX.md`.
- Added `Reports/evidence/PLAN-0021/r1/defect_matrix.csv`, this report and its evidence logs. No pre-existing report was edited.
- Journal canonical records ended at 0060 although derived INDEX/STATE/reports claimed 0061–0063. Preserved the latter as `.md.txt` evidence under `Reports/evidence/PLAN-0021/r1/journal_derived_prior/`, then ran the helper's `repair` and `verify`; canonical request 0061 now records this intake. The orphaned derived reports are historical claims, not canonical numbered records.

## Exact commands and observed results

| Command | Observation |
|---|---|
| `git status --short --branch`; `git log -1 --format='%h %s'` | Existing heavily dirty `main...origin/main`; HEAD `234dd61`. [Status snapshot](evidence/PLAN-0021/r1/git_status_baseline.txt) and [diff stat](evidence/PLAN-0021/r1/git_diff_stat_baseline.txt) preserved. |
| `Get-FileHash ATIAF_SCIENTIFIC_AND_TECHNICAL_AUDIT_REMEDIATION_PLAN.md -Algorithm SHA256` before move; verified hashes of moved file and archive | All three matched the original SHA-256 above; original root path absent after relocation. |
| `{LOCAL_USER}/AppData/Local/Python/pythoncore-3.14-64/python.exe .agent_resources/GIS-Development-Skills/scripts/development_journal.py verify --project .` | Initially failed: generated INDEX changed; after evidence preservation and `repair`, valid 60 records; after intake add, valid 61. |
| `{LOCAL_USER}/AppData/Local/Python/pythoncore-3.14-64/python.exe -m unittest discover tests` | Initial 203-test run had one link-test failure caused by the just-preserved orphan journal `.md` files in the evidence folder. Renamed only those evidence snapshots to `.md.txt` to keep their bytes while excluding them from live Markdown link checks. Fresh [clean baseline](evidence/PLAN-0021/r1/headless_baseline_clean.txt): **203 tests, OK, exit 0**. The first failing log is also retained. |
| `python -m pip show numpy rasterio shapely pyproj` using the executable above | Python 3.14.7; NumPy 2.5.3, Rasterio 1.5.2, Shapely 2.1.2, PyProj 3.8.0. |

## Reproduced source findings

The machine-readable [defect matrix](evidence/PLAN-0021/r1/defect_matrix.csv) covers ATF-01–16 with current, provisional statuses. In the current dirty source: `workflow.py` defaults quality masking to `Cloud_Only_Arid`; `masks.py` omits C2 cirrus, cloud shadow and dilation in that mode. `Water_Protected` clears the entire invalid mask for water without a cloud bit, including Fill/Snow combinations; `QA_RADSAT` in `None` mode returns all pixels clear. These are source-confirmed; no real-scene true/false-positive accuracy is inferred. `NDSI_SALINITY` code uses SWIR1/NIR while historical report 0032 states Red/NIR. The current temperature code already removes guessed Planck/atmospheric defaults and no longer swallows NDVI write failures; those older findings need revised, narrower verification rather than duplicate edits. Direct NDVI paths and cache fingerprints still diverge.

The USGS Collection 2 QA reference distinguishes Fill, Dilated Cloud, Cirrus, Cloud Shadow and Water bits; QA_RADSAT marks band saturation and other sensor conditions. Primary source: https://www.usgs.gov/landsat-missions/landsat-collection-2-quality-assessment-bands . The official L8/9 SR QA page notes aerosol and CFMask quality fields: https://www.usgs.gov/landsat-missions/landsat-8-9-surface-reflectance-quality-assessment . These references support investigating conservative hard/optional mask separation; they do not validate the project's arid-mode recovered pixels.

## Verification scope and next action

- **PASS T1:** 203 headless baseline tests after archive-only link fix; source-level reproduction of ATF-01, 05, 06, 07 and 09.
- **NOT RUN:** New RED truth table; actual Pro/QGIS GIS-host operations; independent real-product, field, clean-install, and scientific reference checks. GIS host used: none in this phase. Science QA is limited to source inspection and primary QA schema comparison.
- **Licenses:** No data, code, catalog or icons downloaded/vendored. Existing original MIT code and local user imagery preserved. References only.
- **Blocked:** Full sensor/field acceptance needs suitable products and independent labeled samples. No claim of full project or PLAN-0021 completion.
- **Next action:** Add RED QA truth-table cases for ATF-01/06, implement conservative defaults and hard-invalid preservation in minimal stages, run old/new tests and compare real imagery if available.
