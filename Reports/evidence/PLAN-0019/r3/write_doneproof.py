from pathlib import Path
import json,re
ROOT=Path(__file__).resolve().parents[4];E=Path(__file__).parent
original=json.loads((E.parent/'acceptance_plan_r1.json').read_text('utf-8'))
statements=original['tasks'][0]['acceptance_criteria']
plan=(ROOT/'Development_Plans/Active/PLAN-0019_Legacy_Imagery_and_Geological_Outputs_Audit.md').read_text('utf-8')
r3=re.findall(r'^- (R3-\d+): (.+)$',plan,re.M)
assert len(statements)==14 and len(r3)==7
criteria=[]
for i,s in enumerate(statements,1):
    criteria.append(dict(id=f'AC{i:02}',statement=s,status='partial',
        reason='Original scope retained verbatim, not closed by this usability revision. r3 verifies supplied Landsat numerical/QA/native subset; prior audit documents and all-sensor matrix are historical evidence, not fresh proof of all products, selected methods, live GUI or field reference.',
        evidence=[dict(type='artifact_readback',reference='parent_corroboration.json',observed='Nine supplied-scene products independently checked; original plan source SHA unchanged; bounded coverage only',result='pass',revision='r3')]))
details={
 'R3-01':('partial','pro_invocation_paths_fix.txt','Isolated -s GP caller could not import Rasterio; actual EN/AR AUTO/CRC1 GP passed after invocation bootstrap. Actual supplied legacy GP passed. Open in-app executable/GUI not captured.'),
 'R3-02':('verified','native_qgis_simple_final.txt','Basic recipe controls and queued RGB renderer EN/AR pass; no enhanced output or preview; Pro corresponding 2 native tests pass, 203 headless regressions pass.'),
 'R3-03':('partial','native_pro_regression_final.txt','All seven study/output-last parameters verified in Pro; real short names and synthetic native outputs across tools plus collision/Unicode regression checks pass. Full interactive seven-tool bilingual journeys/concurrent report-index recovery not run.'),
 'R3-04':('partial','headless_final.txt','Saved auto-NDVI equals standalone NDVI and independent RTE scalar; metadata K values/no guessed atmosphere/official-ST gates pass. Native synthetic thermal pass; no real ancillary inputs or field truth for legacy retrieval.'),
 'R3-05':('partial','parent_corroboration.json','Nine actual independent arithmetic/readback products and complete RGB source masks pass; no source stat/MTL changes; full60,616,171 legacy QA oracle pass after fix. Other real products/field reference remain unavailable.'),
 'R3-06':('partial','built_package_identity.txt','203 headless, Pro2+8, QGIS2+11, relocated ZIP and isolated wheel/source/help identity; desktop/mobile bilingual offline portal pass. Clean-machine installation and live GIS GUI remain not run.'),
 'R3-07':('verified','reviewer/review_20261122_155038_afb415/review_results.json','Independent post-implementation agent ran9 real products and followup QA/orphan tests; fixes corroborated. Agent hit usage limit before narrative REVIEW.md; parent read receipts and wrote delivery report, no fabricated agent sign-off.')}
for key,s in r3:
    status,ref,observation=details[key]
    row=dict(id=key,statement=s,status=status,evidence=[dict(type='artifact_readback',reference=ref,observed=observation,result='pass',revision='r3')])
    if status!='verified':row['reason']=observation
    criteria.append(row)
request='LEGACY-IMAGERY-GEOLOGICAL-OUTPUTS-20261115'
bound=dict(request_id=request,revision='r3',source_sha256=original['source_sha256'],tasks=[dict(id='PLAN-0019',acceptance_criteria=[c['statement'] for c in criteria])])
proof=dict(schema_version='1.0',request_id=request,task_id='PLAN-0019',revision='r3',overall_status='partial',criteria=criteria)
(E/'acceptance_plan_r3.json').write_text(json.dumps(bound,ensure_ascii=False,indent=2)+'\n','utf-8')
(E/'doneproof_r3.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n','utf-8')
print('Bound all14 original criteria plus7 current revision criteria; overall PARTIAL, no omitted original criteria')
