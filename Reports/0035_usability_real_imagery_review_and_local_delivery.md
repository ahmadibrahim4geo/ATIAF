# 0035 — Usability, real imagery review and local development delivery

**2026-11-22 · PLAN-0019 r3 · IMPLEMENTED / PARTIAL ACCEPTANCE · local1.0.6.dev0.** Base Git main234dd61; working changes retained, no commit/push/publication. [Working plan](../Development_Plans/Active/PLAN-0019_Legacy_Imagery_and_Geological_Outputs_Audit.md). This new report corrects the earlier0031/0032 completion/science assertions; those reports remain historical records. The approved execution request follows discussion and explicitly includes an independent agent after implementation.

## Delivered behavior

- Geological Color Composites now exposes one ready composition selector. AUTO uses Landsat8/9 7-5-3; source-checked CRC1/CRC2 remain selectable. No public custom-channel/import, stretch, gamma, saturation, enhanced-display or temporary-preview controls. Basic runs save calibrated Float32 analytical RGB, metadata and bilingual reports; they do not sample a stretch or generate Byte display/preview files. Explicit `basic_output=False` retains old core compatibility for callers/tests, not the native basic dialog.
- Pro restores the current interpreter's **already installed** compatible user-site path at `updateMessages` and `execute`, because GP can reset paths after toolbox metadata loading. This was reproduced by an actual `-s` GP caller missing Rasterio, then verified through EN/AR execution. No pip install or global environment mutation. Missing runtime errors attach to sensor/environment context; empty calculation warnings attach to calculation controls rather than a valid input folder.
- All seven tools retain optional study label and output-last behavior; shared writers now use short method/acquisition-date stems for spectral, thermal, geology, urban, environment and temporal outputs. Temporal differences retain both acquisition dates. Full source/level/run provenance stays in directories/reports. Examples: `Fayoum_753_20140822.tif`, `NDVI_20261105.tif`. Conflicts add `_v02`, not UUID/full scene IDs. RGB metadata/QA companion files share that version. Orphan sidecars are protected, and atomic final reservation rejects a competing writer instead of replacing its raster. Complete report-index transactions/crash recovery are not claimed.
- Thermal NDVI is first/default and the only vegetation driver with an implemented thermal equation. It is calculated from calibrated red/NIR, saved, and that persisted raster is actually read by the emissivity/RTE model. Advanced reuse/overrides are optional. Planck constants resolve from actual thermal metadata; guessed sensor constants and atmospheric1/0/0 defaults were removed. Real atmosphere, justified NDVI thresholds/emissivities and provenance remain necessary. Official Kelvin L2 ST is scaled once, never re-corrected with NDVI. Missing inputs produce an explicit reason.
- Removed the undocumented0.0001 optical floor across affected pipelines: formulas retain signed calibrated values and retain domain/QA/denominator checks. NaN/NoData is correct for invalid pixels. Smaller masked area cannot demonstrate recovered rocks or correct temperature.

## Independent review and actual data

After staged implementation and tests, agent `/root/independent_real_data_review` ran a separate Float64/MTL/source-mask oracle on both supplied folders. Its computation does not use core formulas as its reference. Nine products passed: AUTO753, CRC1, NDVI and Iron Oxide on each scene, plus modern official Celsius ST. [Independent JSON](evidence/PLAN-0019/r3/reviewer/review_20261122_155038_afb415/review_results.json), [review script](evidence/PLAN-0019/r3/reviewer/review_real_data.py), [parent corroboration](evidence/PLAN-0019/r3/parent_corroboration.json).

| Input | Grid and sampling | Largest sampled absolute error |
|---|---|---|
| Legacy `LC81760392014234LGN00`, 2014-08-22, pre-Collection L8 L1T | 7711×7861,30m,EPSG32636;2679 stable native samples/product | CRC1≈1.39e-6; NDVI≈1.61e-7 |
| Modern `LC09_L2SP_174043_20261105_20261110_02_T1`, 2026-11-05 | 7611×7751,30m,EPSG32636;2754–2755 stable samples/product | CRC1≈3.19e-6; official ST≈2.76e-5°C |

Tolerance was `1e-5 + 2e-5*abs(Float64 reference)`; sampled ratios exclude near-zero denominators below0.005 for stable arithmetic comparison. Full raster moments/NoData/finite checks also ran. For all four RGB products, complete per-pixel source-mask oracle disagreement was **zero**; this full-mask claim does not apply to the other five products. CSV receipts retain100 native sample positions/product, every RGB channel. Parent reopened every receipt value and grid, checked correct UTF8 Arabic metadata against registry, and rechecked source file sizes/mtimes and MTL SHA256. No source changes observed; full-band content hashing was not performed.

The reviewer found two material defects, now fixed:

1. Legacy arid QA had retained medium/high-confidence clouds. The actual60,616,171-pixel QA raster contains160,963 such nonfill pixels, including78,714 high confidence. Corrected shared pre-Collection decoding preserves cloud/snow exclusions while optionally relaxing cirrus. Fresh-process followup reports zero oracle mismatch and zero flagged clouds retained: arid40,394,368 clear versus strict40,394,219. The149 difference is a mask-policy difference, not independently confirmed geology. The duplicate composite decoder was replaced with the shared decoder; a new regression verifies explicit `None` behavior.
2. An orphan metadata JSON could be overwritten if its raster had disappeared. Allocation now checks companion paths. Independent followup preserved the old SHA256 and wrote `Orphan_753_20230520_v02.tif`. [Followup evidence](evidence/PLAN-0019/r3/reviewer/followup_20261122_155611_2851d/followup.json).

Reviewer concern about Arabic mojibake did **not** reproduce when reading JSON correctly as UTF8; generated `preset.ar` matches the source registry exactly. No blind Arabic rewrite. The agent hit its usage limit before writing a narrative REVIEW.md. Its executable checks/JSON/CSV are preserved; parent corroborated them and authored this report. This is not a fabricated independent narrative sign-off.

Actual native **ArcPy GP** then processed the supplied legacy folder through both Geological Color Composites and Geological Analysis/Iron Oxide. Matching strict QA produced **full-pixel equality** to both independent references, with identical CRS/grid. [Receipt](evidence/PLAN-0019/r3/native_pro_real_readback.json), [log](evidence/PLAN-0019/r3/native_pro_real_matched_qa.txt). Products are under `Testing Results/PLAN-0019_r3/native_pro_0b34d3ae/`. This proves native GP, not clicking the user's currently open Pro pane. The first comparison used native default arid versus reference strict and failed mask equality; its log/results were preserved, the harness explicitly matched QA and reran. No application formula was changed to force agreement.

## Commands and observed checks

Commands ran from `{LOCAL_WORKSPACE}/ATIAF`. `PY` below means exact executable `{LOCAL_USER}/AppData/Local/Python/pythoncore-3.14-64/python.exe`; `PRO` is `C:/Program Files/ArcGIS/Pro/bin/Python/Scripts/propy.bat`; `QGIS` is `C:/Program Files/QGIS 4.2.3/bin/python-qgis.bat`, with `QT_QPA_PLATFORM=offscreen`. Pro observed Python3.13.7, NumPy2.2, Rasterio1.5.2; exact paths in [runtime receipt](evidence/PLAN-0019/r3/exact_pro_runtime.json). Native runs are separate from mocked tests.

| Exact command after substituting executable above | Observed result / log under `Reports/evidence/PLAN-0019/r3/` |
|---|---|
| `PY -m unittest discover tests` |203 PASS,13.885s; `headless_final.txt` |
| `PRO -s tests/native_arcgis/test_simple_user_workflow.py` |2 PASS,8.511s; EN/AR AUTO/CRC1 actual GP and seven-tool parameter order; `pro_invocation_paths_fix.txt` |
| `PRO tests/native_arcgis/test_arcgis_workflow.py` |8 PASS,7.750s; spectral/CRS, thermal, geology, urban, environment, temporal and error gates; `native_pro_regression_final.txt` |
| `QGIS tests/native_qgis/test_composites.py` |2 PASS,6.775s; EN/AR basic native controls, execution and queued multiband renderer; `native_qgis_simple_final.txt` |
| `QGIS tests/native_qgis/test_qgis_provider.py` |11 PASS,5.028s; `native_qgis_regression_final.txt` |
| `PY Reports/evidence/PLAN-0019/r3/reviewer/review_real_data.py` |9 independent real products PASS; recorded commands/JSON/CSV under `reviewer/` |
| `PY Reports/evidence/PLAN-0019/r3/reviewer/check_followup_integrity.py` |Fresh-process QA/orphan followup PASS; `reviewer/followup_retry_command.txt` and followup JSON |
| `PRO Reports/evidence/PLAN-0019/r3/native_pro_real.py` |2 actual legacy outputs, full-pixel parity PASS with explicitly matched QA; `native_pro_real_matched_qa.txt` |
| `PY tools/build_documentation.py` |Root and EN/AR offline HTML rebuilt; `docs_build.txt` |
| `PY tools/validate_package.py` |Structural files/JSON/links PASS; `structure_final.txt`; does not certify GIS |
| `node tools/test_documentation.mjs` |Desktop1400×1100 and mobile390×844 PASS;65 cards/search/filter/EN-LTR/AR-RTL/images/no overflow; `documentation_browser.txt` |
| `PY tools/build_qgis_plugin.py` |New immutable1.0.6.dev0 ZIP; `plugin_build.txt` |
| `PY -m pip wheel . --no-deps --no-index --no-build-isolation --wheel-dir dist` |Local wheel built; `wheel_build.txt` |
| `PY tools/test_built_packages.py` |Wheel/core/QGIS adapter/bilingual help source identity and isolated installed wheel PASS; `built_package_identity.txt` |
| `QGIS tests/native_qgis/test_packaged_plugin.py` |Relocated ZIP, native seven-algorithm provider, NDVI and basic RGB readback PASS; `native_packaged_plugin.txt` |
| `PY Reports/evidence/PLAN-0019/r3/corroborate_delivery.py` |All9 product CSV/readback receipts, source stats/MTL, original plan SHA, Arabic UTF8 and package/source hashes corroborated; `parent_corroboration.txt/json` |
| `PY .agent_resources/GIS-Development-Skills/scripts/verify_completion.py Reports/evidence/PLAN-0019/r3/doneproof_r3.json --plan Reports/evidence/PLAN-0019/r3/acceptance_plan_r3.json` |Structure/plan binding valid, overallPARTIAL; `doneproof_check.txt`. Checker does not authenticate observations. |

Intermediate failures are preserved: baseline192 had an existing broken lifecycle link; initial edit/test-harness errors were corrected before final203 pass. Early isolated Pro harnesses incorrectly imported Rasterio in the caller; the corrected meaningful GP test then exposed the real invocation path-reset defect and passed only after its fix. Initial QGIS UI fixture lacked a message bar; corrected native fixture passes. Pro GDAL logs a missing CF-1 name-database warning and startup diagnostics; observed final exit statuses/readbacks pass. No CF processing support is asserted. No failing attempt was silently converted into a success receipt.

## Local artifacts, changes and provenance

- Local QGIS ZIP `QGIS Tools/Distribution/ATIAF-QGIS-1.0.6.dev0.zip` (ignored build artifact), 3,664,233 bytes, SHA256 `7be18bbb68b840eec7f48ae4b6ca4abe8d3e8a91e96d8c6fa344269501f1c385`.
- Local core wheel `dist/atiaf-1.0.6.dev0-py3-none-any.whl` (ignored build artifact), 154,994 bytes, SHA256 `ea6a38985221b2df23b75194de284e06d46b389abfd6ea602c25b9724ecd536f`.
- Earlier packages/results remain untouched.1.0.5 appears in historical CHANGELOG but was not the actual source/package version;1.0.6 avoids confusing or reusing it. No satellite imagery, extracted external ENVI catalog, GIS vendor runtime or credentials are included in either new artifact.
- Core changes: `basic_composites.py`, shared `ui_schema.py`, `workflow.py`, composite engine, optical indices/geology/environment, NDVI retrieval, workspace/atomic/windowed writers, urban/temporal naming. Native adapters/panel, tests, runtime diagnostic and legacy verification helper updated. EN/AR composite/thermal/workspace/start/install help, READMEs, CHANGELOG, support registry and matching specification/decision D-034 updated. Lifecycle references in0029/0030/PLAN0020 repaired only; earlier evidence prose retained. Final code SHA manifest is in parent corroboration; [working tree list](evidence/PLAN-0019/r3/working_tree_delivery.txt) records exact changed paths.
- Approved skills checkout6f1aecc1282ce301161477685daa048dd165116b verified, original source MIT. Formulas/primary sources are cited in synchronized EN/AR help; no third-party implementation vendored, no data/network upload, hidden download, new paid service or upstream skill modification.

## Acceptance and handoff

[DoneProof r3](evidence/PLAN-0019/r3/doneproof_r3.json) binds **all14 original acceptance statements verbatim plus7 r3 criteria**; no original requirement dropped. R3-02 and07 verified;01/03/04/05/06 are partial because their broader interactive/real-model/installation scope remains outside the observed evidence. Implementation and the listed tests are delivered; full project acceptance is not.

Not run/unavailable: actual currently open Pro GUI executable/path capture and click-through before/after messages; full interactive seven-tool EN/AR journeys and clean-machine installation; real Sentinel2/ASTER/C1/TM/ETM/MSS validation; independent rocky/agricultural/coastal field reference; true legacy LST atmospheric inputs and thermal ground truth. QGIS offscreen Arabic panel was inspected and own text is readable/RTL; host-generated `[optional]` follows host locale and is not proof of an Arabic-localized full host installation. Catalog/fixture evidence does not certify these gaps. NoData and negative/unbounded ratios can be scientifically expected; do not hide them to improve appearance.

Legacy NDVI-assisted LST without atmosphere was deliberately rejected with `requires explicit finite input: transmittance` and no output raster. Modern official ST and synthetic local RTE passed; no real legacy corrected-LST or field accuracy claim. Additional vegetation indices remain unsupported in this thermal model until separately justified equations are supplied.

PLAN-0019 remains **Active r3**; no premature Completed move. Pristine source archive SHA256 `3A00DBDEECEF2412DD2789FF0132D9C567F5250E29942C17D9A9233BE17721F3` reverified; no duplicate supplied plan in root. State/index links updated to this report. Next independent acceptance step: reopen/refresh the tool in the user's actual GIS session and capture native interaction; separately supply missing reference products/ancillary/field evidence if full scientific closure is required.

**Journal gap:** canonical records end0060 while generated STATE/INDEX claim63; helper rejects INDEX. No missing records invented, no old history overwritten and no claimed numbers reused. Reports0033–0035 provide visible request/work/handoff continuity pending canonical reconciliation. This gap is not presented as repaired.

نُفذت التعديلات واختُبرت على المرئيتين المتاحتين، ثم راجعها إيجنت مستقل وكُشفت وأُصلحت مشكلتا قناع السحب وحفظ البيانات الوصفية. نجحت مقارنة مخرجات Pro الحقيقية بكسلًا ببكسل بعد توحيد الجودة. تبقى الخطة نشطة للفحوص التفاعلية والميدانية والمنتجات غير المتاحة؛ لا يعني نجاح الحساب اعتماد نوع الصخور أو حرارة قديمة دون بيانات الغلاف الجوي.
