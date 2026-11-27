# 0040 — Scientific README, indexes and main publication

**2026-11-27 · PLAN-0021 r2 · PUBLICATION FOLLOWUP / SCIENTIFIC ACCEPTANCE PARTIAL.** The owner explicitly requested an updated report, README and indexes and authorized a normal direct push to `main`. This supersedes the earlier publication hold recorded in reports 0036–0039. It does not approve field accuracy, a stable release or closure of the 13 scientific acceptance criteria. Reports [0038](0038_scientific_audit_baseline_and_reproduction.md) and [0039](0039_qa_salinity_and_ndvi_scientific_remediation.md) remain the detailed baseline and bounded remediation record.

## Errors addressed and visible effect

| Finding | Verified change | Limit |
|---|---|---|
| ATF-01 | `Full_Strict` is the new shared/Pro/QGIS QA default; arid mode requires an explicit choice. Read-only Landsat 9/8 bit comparisons found 27,788/149 pixels admitted only by arid mode. | Counts are coverage, not cloud or geology truth. |
| ATF-06 | Water protection no longer revives Fill/Snow. Disabling optional QA still keeps available Fill, saturation and SCL structural exclusions. | Other products, band-specific saturation and labeled validation remain. |
| ATF-05 | Ambiguous legacy SWIR1/NIR `NDSI_SALINITY` is gated; prior rasters remain. New `NDSI_SALINITY_FAO_V1` uses a cited FAO Red/NIR example for eligible Landsat 8/9 C2 L2 SR. On identical valid pixels it is `-NDVI`. | It is not EC or measured salt concentration. No field calibration. |
| ATF-07 | Thermal helper calls the shared base NDVI calculation; thermal emissivity exclusions remain separate. | Full real cross-tool thermal parity is outstanding. |
| ATF-09 | Spectral-index fingerprint includes QA mode, available QA/metadata inputs, product level/unit, engine/method revision and output CRS. | No validated cache-reuse shortcut or all-engine collision analysis. |

The earlier PLAN-0019 r3 improvements also remain in this source tree: simpler geological RGB recipes, optional short study labels, shared thermal NDVI, Pro dependency loading and protection of prior outputs. This followup updates their public explanation; it does not claim those earlier scientific/native gaps are closed.

## Files changed and publication scope

- English/Arabic `README.md` and `README.ar.md`; `documentation/site_template.html` and generated root/documentation `index.html`; `CHANGELOG.md`.
- `Development_Plans/Active/PLAN-0021_ATIAF_Scientific_and_Technical_Audit_Remediation.md` revision annotation, `Development_Plans/INDEX.md`, `Reports/INDEX.md`, `PROJECT_STATE.md`, this report and the journal handoff.
- Existing implementation/tests/help/registries and reports from local PLAN-0019 r3 and PLAN-0021 r1 phases accompany the documentation so that described behavior is present on `main`.
- Public copies of 50 previously local report/evidence files have workstation path segments replaced by `{LOCAL_USER}`/`{LOCAL_WORKSPACE}`. Byte-original copies are preserved only under ignored `Testing Results/Publication_Raw_Evidence_20261127/`. This path redaction does not alter numerical test observations, but redacted scripts/logs need local path substitution to replay. Satellite scenes, derived rasters and local package ZIP/wheel files are excluded from publication.

## Validation and publication receipt

Commands run from the repository root. `PY` is the local Python 3.14 interpreter; QGIS native tests use QGIS 4.2.3 offscreen. ArcGIS Pro native execution was attempted in report 0039 and blocked by `arcpy` import startup. No Pro pass is inferred for this revision.

| Command/check | Observed result |
|---|---|
| `PY tools/build_documentation.py` | PASS: root and documentation portals plus EN/AR HTML help generated without network. |
| `PY -m unittest discover tests` | **212 tests OK** after excluding the ignored raw backup Markdown files from repository link discovery. Initial rerun had one broken-link failure because the backup copied `.md` files into `Testing Results/`; those local backup filenames were changed to `.md.txt`, leaving the originals and public reports intact. |
| `QT_QPA_PLATFORM=offscreen QGIS tests/native_qgis/test_qgis_provider.py` | **12 tests OK** in QGIS 4.2.3 offscreen. |
| `PY tools/validate_package.py` | **STRUCTURAL VALIDATION PASS** after the same local-backup filename correction. |
| `node tools/test_documentation.mjs` | **FAILED:** four attempted viewports could not expose the local test endpoint. The generated HTML and structural links were checked, but browser interaction for this revision remains unverified. |
| `git ls-remote origin refs/heads/main` | Remote `main` was `234dd615c41884492cbb7bdfbf2defcf8173340e`, matching the local base before publication. |
| Staged file/path/secret/imagery scan | 271 source/document/evidence files staged before this report's final update; no `Testing Data/`, `Testing Results/`, raster, wheel or ZIP candidates and no added workstation-path/known token markers. `git diff --check` reported intentional trailing Markdown line breaks in the byte-identical source plan and captured raw logs, plus one trailing space in an ArcGIS test line that was corrected before commit. |
| `git commit`; `git push origin main`; remote readback | Authorized next step. The final publication receipt will be a new numbered report after remote verification. |

Science QA remains bounded by report 0039: independent full Landsat 9 FAO raster readback checked 58,992,861 cells with zero mask and numerical tolerance disagreements; QA comparison was a read-only bit-expression oracle on the two available Landsat scenes. These are numerical/logic checks, not field salinity or geology validation. Source citations are the FAO GSSmap Technical Manual Table 3.2 and USGS Collection 2 QA/NDMI documentation linked in report 0039. Original project code remains MIT; no third-party code, imagery, data collection or catalog records were vendored for this followup.

**State and next action:** PLAN-0021 stays Active/PARTIAL. Push the reviewed development source directly to `main`, verify its remote SHA, then write a separate publication receipt. Continue thermal metadata and QA audit, full method/sensor matrices, failure/recovery cases, native Pro and other product checks, field/clean-install acceptance. The repository publication is a development-source handoff, not a scientific release.

بالعربية: أُصلح قناع الجودة الافتراضي وحماية الماء، وفُصل المؤشر القديم الملتبس عن نسخة FAO الموثقة، ووُحد حساب NDVI الأساسي وربطت بصمة النتائج بإعدادات الجودة. أحدث التحقق 212 اختبارًا برمجيًا و12 داخل QGIS، بينما تحقق Pro الحالي والتثبيت النظيف والدقة الميدانية ما زالت مفتوحة. طُلب النشر المباشر على `main` صراحةً، مع بقاء خطة التدقيق نشطة وجزئية.
