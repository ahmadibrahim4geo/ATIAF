# 0041 — Direct main publication receipt

**2026-11-27 · PLAN-0021 r2 · SOURCE PUBLISHED / SCIENTIFIC ACCEPTANCE PARTIAL.** This report closes the direct-main publication action authorized by the owner, following [preflight report 0040](0040_scientific_readme_index_and_main_publication.md). It does not close PLAN-0021 or claim stable scientific release.

## Publication evidence

| Exact action | Observed result |
|---|---|
| `git commit -m "docs: publish verified ATIAF audit fixes and evidence"` | Commit `23980d647c7d41b33da23de27b9660616a872e39` on local `main`; 273 files changed, including source fixes, EN/AR README/index, registries, tests, plans and evidence. |
| `git push origin main` | Exit 0: `234dd61..23980d6 main -> main`. Normal push, no force. |
| `git ls-remote origin refs/heads/main`; `git rev-parse HEAD` | Both returned `23980d647c7d41b33da23de27b9660616a872e39`. `git status --short --branch` showed clean `main...origin/main` immediately after push. |
| GitHub Actions for that SHA | [Pages build and deployment](https://github.com/ahmadibrahim4geo/ATIAF/actions/runs/45983597330) **succeeded**. [Headless package verification](https://github.com/ahmadibrahim4geo/ATIAF/actions/runs/45983597825) **failed** at Markdown/JSON structure validation, before fixture/package steps. The only reported broken links targeted ignored local ZIP/wheel artifacts from historical report 0035. |

## Hosted check correction

The host checkout intentionally has no `QGIS Tools/Distribution/ATIAF-QGIS-1.0.6.dev0.zip` or `dist/atiaf-1.0.6.dev0-py3-none-any.whl`. Report 0035 linked to those local files, so the hosted link checker failed although the local checker passed with the files present. The followup changed just those two Markdown links into plain artifact names and retained the recorded byte counts and SHA256 values. No package binary or scientific calculation changed. Local `PY tools/validate_package.py` returned **STRUCTURAL VALIDATION PASS**, and `PY -m unittest discover tests` returned **212 tests OK** after this correction. A followup normal push will rerun hosted CI; the hosted outcome is checked separately after that push.

**Delivered files and fixes:** [README.md](../README.md), [README.ar.md](../README.ar.md), both generated `index.html` portals, [report 0039](0039_qa_salinity_and_ndvi_scientific_remediation.md), supporting implementation/tests/EN/AR science help and report 0040. The verified corrections are conservative QA defaults, Water/Fill/Snow and structural invalidity, gated ambiguous legacy salinity, a separate versioned FAO Red/NIR proxy, shared base NDVI and QA-aware spectral-index provenance. Earlier PLAN-0019 r3 local improvements were also published with their report and bounded evidence. Detailed numerical effects and unchanged limits are in 0039/0040.

**Tests and GIS host:** 212 headless tests, 12 native QGIS 4.2.3 offscreen tests, documentation generation and package structure passed before commit. `node tools/test_documentation.mjs` failed at the local browser endpoint on four viewports, so interactive portal behavior for this revision is unverified. Current ArcGIS Pro `arcpy` import stalled, so no Pro native acceptance is inferred; older Pro checks in report 0035 are historical. Real Landsat 9 FAO output had zero mask/numerical tolerance disagreements over 58,992,861 cells, but no field salinity or geology truth was established. No new external source was vendored; project source remains MIT and imagery, derived rasters and package artifacts remained local/ignored.

**State and next action:** PLAN-0021 remains Active/PARTIAL with all 13 original acceptance criteria still partial. Publish the hosted-link correction and this receipt to `main`, verify remote SHA and the subsequent CI. Continue thermal QA/metadata, scientific method and sensor matrices, real/native/clean-install/field acceptance. CI status is separate from local and scientific acceptance.

بالعربية: رُفعت تعديلات الإصلاحات المثبتة وملفات القراءة والفهرسة والتقارير مباشرة إلى `main`، وتطابق رقم الـ commit محليًا وبعيدًا. خطة التدقيق العلمي ما زالت نشطة وجزئية؛ لم يكتمل اختبار Pro الحالي أو التحقق الميداني.
