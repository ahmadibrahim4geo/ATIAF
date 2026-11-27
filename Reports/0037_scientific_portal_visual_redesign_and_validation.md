# 0037 — Scientific portal visual redesign and validation

2026-11-22 · PLAN-0019 r3 visual documentation followup · **Portal design VERIFIED; user tool approval and broader scientific acceptance remain pending.** Git base main234dd61 preserved. No commit, push, merge, publication, deployment, package rebuild or analysis processing.

User requested a substantially more professional HTML index appropriate to an accurate scientific product. The existing shared portal was redesigned and both entry points rebuilt: [root index](../index.html) and [documentation index](../documentation/index.html). The existing plan records the authorized scope/acceptance; no duplicate work plan allocated.

## Delivered design

- A coherent scientific editorial layout: ink/navy, paper surfaces and restrained spectral accents; stronger heading hierarchy, consistent spacing, readable text measure and a compact sticky navigation bar. Original owner logo/banner preserved with correct proportions. The banner remains explicitly illustrative, not evidence of a satellite result.
- Split hero introduces the product and a framed input/calibration/output workflow. The NDVI equation is labeled illustrative; no invented output map, accuracy number or fabricated experiment added.
- Seven tool cards have original consistent SVG icons, concise purpose text, example acronyms, documentation links and buttons that filter the scientific library. Geological Composites has a distinct card without claiming its enhancement options remain public.
- All65 current definitions remain discoverable. A filter sidebar, visible field labels, empty state, reset action and collapsible meaning/bands/units/limits/reference details make the library easier to scan. Formulas remain left-to-right inside Arabic. Enter operates native disclosure controls; no hover-only access.
- Separate workflow, host installation, verification, current changes and project sections.203/10/13/9 are the **previous report0035 observations**, clearly distinct from field accuracy and user approval. Unavailable real Sentinel2/ASTER/field/clean-install scope remains explicit. Publication hold remains visible in both languages.
- EN/LTR and AR/RTL mirrored layouts, responsive card grids,44px primary interactive targets, visible focus, labels/live result count, reduced-motion rules and print styles. No CDN, external font, UI library or runtime package required. CSS/JS are inlined during build; local owner images remain relative assets.

Source: `documentation/site_template.html`, new `documentation/portal.css` and `documentation/portal.js`; `tools/build_documentation.py` inlines the maintained sources and sets the correct documentation base for each entry point. This fixes dynamic tool-help paths at root as well as under documentation. `tools/test_documentation.mjs` now verifies the redesigned interactions, root-mode links and additional viewport sizes. No processing core/host adapter changed in this phase.

UI/UX Pro Max skill accessibility/layout guidance was applied. Its catalog searches returned inappropriate wellness/neumorphism/cybersecurity matches; these were rejected. The scientific editorial direction and SVGs are original work, using general keyboard/contrast/reflow guidance rather than claiming a verified catalog style match. No third-party code/font/icon was downloaded or vendored; original code remains MIT.

## Observed validation

From `{LOCAL_WORKSPACE}/ATIAF`, Python executable `{LOCAL_USER}/AppData/Local/Python/pythoncore-3.14-64/python.exe`:

| Command | Observed result |
|---|---|
| `python Reports/evidence/PLAN-0019/r3/portal_redesign/compose_template.py` |Composed new portal while retaining existing bilingual/scientific text and approval limits. This one-off generator is evidence, not the normal maintenance command. |
| `python tools/build_documentation.py` |Both entry points and offline help rebuilt successfully. |
| `node --check documentation/portal.js` |JavaScript syntax PASS. |
| `node tools/test_documentation.mjs` |Documentation portal: desktop1400×1100, mobile390×844, small phone375×812, landscape844×390 PASS. |
| PowerShell `$env:ATIAF_PORTAL_SOURCE='root'`, then `node tools/test_documentation.mjs` |Root portal, same4 sizes PASS; correct dynamic root help paths. |
| `python tools/validate_package.py` |Local file/JSON/link structure PASS; not a GIS or visual certificate. |
| `python Reports/evidence/PLAN-0019/r3/portal_redesign/verify_design.py` |Both generated pages read back;8 browser viewport runs, source/package hash preservation, source imagery stats/MTL hashes and targeted contrast checks PASS. |
| `python .agent_resources/GIS-Development-Skills/scripts/verify_completion.py Reports/evidence/PLAN-0019/r3/portal_redesign/doneproof.json --plan Reports/evidence/PLAN-0019/r3/portal_redesign/acceptance.json --require-verified` |Scoped design proof consistent/verified. Checker validates structure and binding, not external observations. |

Browser checks in each viewport: images loaded/logo precedes banner; seven tools and65 definitions; EN/AR directions; text search; thematic filtering; tool-card filtering; no-results/reset restoration; native Enter disclosure; focus outline; visible labels; reduced-motion scroll behavior; correct host/help paths; version rendered and no horizontal overflow. The first expanded test failed only at keyboard dispatch because its created headless tab lacked active focus. Activating that test target/focus and sending an actual Enter key resolved the harness error; the assertion was retained. Both failed and successful logs preserved. No app-side keyboard workaround added.

Targeted text contrast ratios: body13.22, muted5.51, primary button14.36, blue link7.63, gated tag5.84, dark-surface secondary9.59. All exceed4.5 for the selected pairs. This is not a full WCAG/screen-reader certification; enlarged system/browser text beyond tested viewport reflow was not separately measured. No dark theme is advertised. Native GIS/data tests were not rerun for a portal-only change.

Parent visually inspected actual Arabic/English hero, tool cards, scientific library and verification sections on desktop/mobile. Screenshots are original headless browser captures, not mockups or edited images. [Arabic desktop](evidence/PLAN-0019/r3/portal_redesign/desktop.png), [English desktop](evidence/PLAN-0019/r3/portal_redesign/desktop-en.png), [library](evidence/PLAN-0019/r3/portal_redesign/desktop-library.png), [verification](evidence/PLAN-0019/r3/portal_redesign/desktop-verification.png), [mobile](evidence/PLAN-0019/r3/portal_redesign/mobile.png).

Receipts/logs: [verification JSON](evidence/PLAN-0019/r3/portal_redesign/verification.json), [documentation browser](evidence/PLAN-0019/r3/portal_redesign/browser_design_retry.txt), [root browser](evidence/PLAN-0019/r3/portal_redesign/browser_root_final.txt), [structure](evidence/PLAN-0019/r3/portal_redesign/structure.txt), [scoped DoneProof](evidence/PLAN-0019/r3/portal_redesign/doneproof.json). Original runtime/adapters and ZIP/wheel hashes still match report0035; source scene sizes/mtimes and metadata SHA remain unchanged. Packages preserve their earlier bundled portal snapshot; no immutable archive overwritten.

## Handoff and publication boundary

The visual redesign is delivered locally. Open `index.html`; after an already open page, refresh to load the new layout. Maintain CSS/JS/template sources and run the documentation builder instead of editing only generated pages.

PLAN-0019 remains Active/partial for original broader scientific/native/field checks. This design proof closes only the explicit visual followup, not user approval or full project acceptance. User's explicit hold remains: wait for tool approval, followed by a separate instruction to publish directly to main. No upload while waiting.

Journal derived/canonical discrepancy recorded in0033/0036 remains unresolved; no canonical records invented or claimed repaired. Report0037 and current plan/state/index updates preserve this phase/handoff. Next: user's visual/tool review, then requested revisions or explicit later publication instruction. Before any future package publication, make a new versioned artifact if its bundled documentation is to include this redesign.

أُعيد تصميم البوابة محليًا بواجهة أوضح للأدوات والمعادلات والأدلة، مع العربية والإنجليزية وشاشات الموبايل. نجحت الفحوص المسجلة دون تغيير محرك الحساب أو المرئيات أو الحزم السابقة. يظل النشر متوقفًا لحين اعتماد صاحب المشروع وطلبه الصريح بالرفع.
