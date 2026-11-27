from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
report='0035_usability_real_imagery_review_and_local_delivery.md'
p=ROOT/'Reports/INDEX.md';text=p.read_text('utf-8').splitlines()
text[1]=f'**Latest: [0035]({report}) — PLAN-0019 r3 implemented;203 headless, Pro2+8, QGIS2+11, nine independently checked real products and native Pro real full-pixel parity. Overall acceptance PARTIAL; remaining GUI/field/installation scope retained.**'
text.append(f'| [{report}]({report}) | 2026-11-22 | PLAN-0019 r3 | IMPLEMENTED / PARTIAL ACCEPTANCE |203 headless; Pro2+8; QGIS2+11;9 independent real products; native Pro legacy RGB/Iron full-pixel parity; local1.0.6.dev0 package/help identity | Live actual-session GIS journey, missing real/reference/ancillary/clean-install checks; preserve journal gap |')
p.write_text('\n'.join(text)+'\n','utf-8')
p=ROOT/'Development_Plans/INDEX.md';text=p.read_text('utf-8')
text=text.replace('**Current r3 work:** PLAN-0019 reopened2026-11-22 for explicitly authorized usability implementation and subsequent independent real-data reviewer. Prior completion assertions below are historical leads.',
    f'**Current r3 delivery:** PLAN-0019 Active/partial, implementation and independent real-data checks delivered2026-11-22 under [0035](../Reports/{report}); local1.0.6.dev0. Prior completed labels below are historical leads, not current full acceptance.')
text=text.replace('Latest delivery report [0032]','Historical delivery report [0032]')
lines=text.splitlines()
for i,line in enumerate(lines):
    if line.startswith('| [PLAN-0019]'):
        line=line.replace('r3 authorized','r3 implemented / partial')
        line=line.replace(' | Source moved',f', [0035](../Reports/{report}) | Source moved')
        line=line.replace('r2 completed with dual-scene real testing','r2 completion label superseded by r3 partial acceptance;9 independent real products and Pro actual legacy parity; GUI/field/clean-install gaps retained')
        lines[i]=line
p.write_text('\n'.join(lines)+'\n','utf-8')
p=ROOT/'Development_Plans/Active/PLAN-0019_Legacy_Imagery_and_Geological_Outputs_Audit.md'
text=p.read_text('utf-8')+f'''
### r3 delivery and retained acceptance — 2026-11-22

Implementation delivered as local1.0.6.dev0, [report0035](../../Reports/{report}).203 headless PASS; Pro2 simple +8 regression PASS; QGIS2 simple +11 regression PASS; independently verified9 real products from the supplied scenes; actual Pro legacy RGB and Iron Oxide full-pixel parity after matching QA. New ZIP/wheel source/help identity and relocated native QGIS plugin PASS. Legacy LST without atmosphere explicitly rejected, not guessed.

R3-02 and R3-07 VERIFIED. R3-01/03/04/05/06 PARTIAL for broader live user-session/all-tool interactive/real ancillary/field/clean-install evidence. All14 original acceptance statements remain bound verbatim in the r3 DoneProof; original broader scope is not silently replaced by fixture or raster-creation success. Native GP is verified; the user's currently open Pro GUI was not inspected. Agent independently saved computation/CSV/JSON/followup receipts but reached usage limit before a narrative handoff; parent corroborated saved evidence and wrote report0035.

Remain Active; no completion archive. Original Source_Archive SHA reverified, no root duplicate. Preserve journal records and its visible derived/canonical discrepancy; reports0033–0035 provide current operational handoff until reconciliation. Next: actual live native session and separately available reference/ancillary/field products for remaining acceptance.
'''
p.write_text(text,'utf-8')
p=ROOT/'PROJECT_STATE.md';text=p.read_text('utf-8');lines=text.splitlines()
# Retain older state as explicitly superseded history, not as current source truth.
start=next(i for i,l in enumerate(lines) if l.startswith('**2026-11-22 current:'))
lines[start]=f'''**2026-11-22 current — [report0035](Reports/{report}), PLAN-0019 r3 Active / partial acceptance, local1.0.6.dev0.** Basic geological recipe selector saves analytical RGB only; metadata-calibrated values retained without a silent reflectance floor. Pro invocation path reset fixed and isolated EN/AR GP verified. Short study/method/acquisition-date names across tools; orphan/competing raster preservation. NDVI computed, saved and actually used for the explicit thermal model; no guessed atmosphere/Planck platform constants or double official-ST correction. Independent post-implementation agent tested9 real outputs from both supplied scenes; full RGB source masks and sampled Float64 formulas pass. Fixed legacy arid cloud exclusion and orphan metadata findings. Parent rechecked receipts, source stats/MTL hashes and UTF8 metadata. Actual Pro GP on the legacy scene produced RGB/Iron matching independent reference at every pixel with matched strict QA.

Observed current tests:203 headless; Pro2 simple +8 regression; QGIS2 simple +11 regression; relocated QGIS ZIP and isolated wheel/source/adapter/EN-AR help identity; offline desktop/mobile65-card portal PASS. New immutable QGIS ZIP and wheel1.0.6.dev0 are local only. Source and earlier outputs/packages preserved; base main234dd61, no new commit/publication. [DoneProof](Reports/evidence/PLAN-0019/r3/doneproof_r3.json) retains all14 original plus7 r3 criteria, overallPARTIAL. Agent saved executable/JSON/CSV evidence but hit usage limit before narrative REVIEW.md; parent corroboration is explicit, not an independent sign-off.

Remaining: user's actual open Pro GUI journey/environment capture, full interactive bilingual/all-tool and clean-machine journeys, unavailable real sensor/reference/field products, defensible real legacy LST ancillary/ground truth. Missing atmosphere correctly blocks legacy LST. Catalog presence/fewer holes/valid numerical colors do not establish lithology or field temperature accuracy. Journal canonical records stop60 while generated STATE/INDEX claim63 and verification rejects INDEX: preserved gap, no invented history or reused numbers; reports0033–0035 carry current handoff.

## Historical snapshots below — superseded where they conflict with report0035

The following earlier state is retained for recovery context. Its completed labels, optical-floor/default-atmosphere behavior and recovered-rock/zero-NoData assertions are not current acceptance claims. Use current source and report0035 above.'''
text='\n'.join(lines)+'\n'
text=text.replace('**Latest delivery — report [0032]','**Historical delivery — report [0032]')
text=text.replace('## Current work — PLAN-0020 Completed','## Historical work — PLAN-0020 Completed')
p.write_text(text,'utf-8')
print('Updated current state, plan/index, reports/index; plan remains Active, old records retained')
