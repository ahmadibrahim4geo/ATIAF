# 0036 — README/index refresh and user approval hold

2026-11-22 · PLAN-0019 r3 documentation followup · **Documentation VERIFIED; tool acceptance pending user review.** Git HEAD remains main234dd61; no commit, push, merge, deployment or publication command executed.

User requested current README/index content and explicitly instructed waiting until tool approval followed by a separate instruction to publish directly to main. Recorded verbatim in the existing Active plan. No duplicate plan ID or new release version allocated.

Updated `README.md` and `README.ar.md` with local1.0.6.dev0 changes: basic ready geological recipes/analytical-only RGB, optional study/short acquisition-date names, saved-and-used NDVI, Pro dependency and legacy QA/metadata preservation fixes. Added report0035 evidence and actual limits:203 headless,10 native Pro,13 native QGIS checks and9 independently reviewed real products. These are the prior observed delivery results, not new GIS tests in this documentation batch.

Updated maintained `documentation/site_template.html`, regenerated root `index.html` and `documentation/index.html`. Corrected six to seven tools, AUTO composition default, and removed overbroad claims that real Sentinel2/ASTER support and elimination of all white holes were verified. Added bilingual latest-changes section, report/help links and visible pending-owner-approval notice. Source and generated pages agree. Existing tool source, ZIP/wheel and earlier results remain unchanged; existing package help is the immutable report0035 snapshot, not a rebuilt copy of this newer portal. Refresh/version package documentation separately if later publication is authorized.

Observed commands from repository root:

- `{LOCAL_USER}/AppData/Local/Python/pythoncore-3.14-64/python.exe Reports/evidence/PLAN-0019/r3/update_readme_and_index.py` — updated documentation source only.
- Same Python `tools/build_documentation.py` — generated offline portals/help successfully.
- Same Python `tools/validate_package.py` — files/JSON/local links PASS; [log](evidence/PLAN-0019/r3/docs_followup/structure.txt).
- `node tools/test_documentation.mjs` — desktop1400×1100 and mobile390×844 PASS: EN/LTR,AR/RTL,65 catalog cards, search/filter, assets, version and no horizontal overflow; [log](evidence/PLAN-0019/r3/docs_followup/browser.txt). Hidden offline browser, no interaction with user windows or external network.
- Same Python `Reports/evidence/PLAN-0019/r3/docs_followup/readback.py` — all4 entry points read back, current copy/approval gate verified; source hashes and existing ZIP/wheel hashes unchanged against report0035 receipt; [receipt](evidence/PLAN-0019/r3/docs_followup/readback.json).
- `git diff --check` — exit0. `git log -1 --format='%h %s'` —234dd61 unchanged.
- Same Python `.agent_resources/GIS-Development-Skills/scripts/development_journal.py verify --project .` — existing failure `generated journal file missing/changed: INDEX.md`; canonical/derived history discrepancy remains preserved. No invented Journal records. Current request/work/handoff recorded in plan and this new human report.

No new scientific algorithms, dependency changes, data processing or runtime installation; GIS host tests were not rerun for a text-only change. Original MIT code/license unchanged; no third-party material added. Original scientific/native/clean-install/field acceptance remains PARTIAL as in report0035. Report/index/state preserve that distinction.

**Publication hold:** owner tool approval has not been received. Do not infer publication permission from tests, documentation completion or a generic continuation. Wait for owner approval and an explicit subsequent instruction to publish to main. Keep changes local until then.

Next: user experiments with the tools; address any observations when requested. No upload while waiting. README/index followup is complete; PLAN-0019 remains Active for its broader acceptance.
