# 0042 — README banner-only presentation and direct-main delivery

**2026-11-27 · PLAN-0019 r4 documentation followup · VERIFIED / PUBLISHED.** The owner requested removing the first logo image from the README and keeping the banner, then uploading directly to `main`. The attached PNG identified the logo visually; it supplied no development instructions. This scoped presentation change does not close PLAN-0019 or PLAN-0021 scientific/native acceptance.

## Change and files

- Removed the opening `documentation/assets/atiaf-logo.png` image line from `README.md` and `README.ar.md`. Each README now opens with its existing `documentation/assets/atiaf-banner.png` line. The logo asset itself and the documentation portal were not changed.
- Recorded this followup in `Development_Plans/Active/PLAN-0019_Legacy_Imagery_and_Geological_Outputs_Audit.md`, `Development_Plans/INDEX.md`, `Reports/INDEX.md`, `PROJECT_STATE.md`, `CHANGELOG.md` and the Agent Development Journal.

## Exact checks and observed results

| Command or readback | Result |
|---|---|
| `git diff -- README.md README.ar.md` | Only two deleted opening logo-image lines; both banner lines retained. |
| `rg -n 'atiaf-(logo\|banner)\.png' README.md README.ar.md` | One `atiaf-banner.png` line in each README; no `atiaf-logo.png` references. |
| `PY tools/validate_package.py` | `STRUCTURAL VALIDATION PASS` (candidate indices 26, planned sensors 19). |
| `git diff --check` | Exit 0; line-ending normalization warnings only. |
| `git commit -m "docs: keep banner only in both READMEs"`; `git push origin main` | Commit `5bb5236561dd208f4b61223a3d1b7a667f38e6dc`; normal push `43b1050..5bb5236 main -> main`, exit 0. |
| `git ls-remote origin refs/heads/main`; `git rev-parse HEAD` | Both returned `5bb5236561dd208f4b61223a3d1b7a667f38e6dc`; clean `main...origin/main` immediately after the push. |
| Read-only GitHub raw readback of both READMEs at that SHA | Each started with exactly one banner line and had zero `atiaf-logo.png` references. |

**GIS host and science QA:** No GIS engine or formula was changed. ArcGIS Pro, QGIS, real imagery and field checks were not run for this documentation-only edit; prior evidence and open scientific limits remain as recorded in reports 0039–0041. No dependency, third-party asset, license or package was changed. Original project code stays MIT. The image asset remains available to the portal; the instruction was scoped to the README presentation.

**Next state:** The requested README presentation and remote delivery are verified. PLAN-0019 stays Active/partial because its earlier scientific/native acceptance gaps remain. PLAN-0021 also stays Active/partial. This report and its indexes are a documentation receipt; their own commit follows this report's creation.

بالعربية: حُذف سطر صورة الشعار الأولى من ملفَي README، وبقي البانر وحده في بداية كل ملف. رُفع التعديل مباشرة إلى `main`، وقُرئ الملفان من GitHub للتأكد من النتيجة. لم تتغير الصورة الأصلية أو الحسابات العلمية.
