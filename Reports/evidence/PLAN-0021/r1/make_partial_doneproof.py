"""Bind partial PLAN-0021 evidence to every original §9 acceptance checkbox."""

import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[4]
SOURCE = ROOT / 'Development_Plans/Source_Archive/PLAN-0021_ATIAF_SCIENTIFIC_AND_TECHNICAL_AUDIT_REMEDIATION_PLAN_original.md'
OUT = Path(__file__).parent
REQUEST = 'ATIAF-SCIENTIFIC-TECHNICAL-AUDIT-20261127'
text = SOURCE.read_text(encoding='utf-8')
section = text.split('## 9. شروط القبول النهائي (Definition of Done)', 1)[1].split('## 10.', 1)[0]
statements = re.findall(r'^- \[ \] (.+)$', section, flags=re.MULTILINE)
if len(statements) != 13:
    raise ValueError(f'Expected 13 original criteria; found {len(statements)}')

reasons = [
    'Confirmed defects reproduced; other ATF issues remain under audit.',
    'QA and salinity corrections are bounded; other ATF-01–07 checks remain.',
    'Synthetic and L9 checks cover selected inputs, not every engine/sensor.',
    'FAO proxy is versioned and numerically verified; thermal and field checks remain.',
    'EN/AR salinity descriptions corrected; full formula catalog audit remains.',
    'Base NDVI shares formula; full Tool01/Tool02 real QA parity and external-input checks remain.',
    'Selected failures and index fingerprint verified; other engines/recovery checks remain.',
    '212 headless and 12 QGIS native checks pass; missing scientific/native scenarios remain.',
    'QGIS native fixture passes; ArcPy import stalled, and full cross-host real parity remains.',
    'Initial support matrix is bounded to tested Landsat cases; other sensors lack real data.',
    'Synthetic, real numeric and native fixture evidence are separated; field proof absent.',
    'Source/output preservation checked for this phase; full seven-tool regression and clean install remain.',
    'Reports/docs/registries updated for this phase; method catalog and release gates remain open.',
]
refs = {
    0: ('Reports/0038_scientific_audit_baseline_and_reproduction.md', 'Source defects and baseline recorded'),
    1: ('Reports/evidence/PLAN-0021/r1/qa_red.txt', 'QA hard-invalid defects reproduced before correction'),
    2: ('Reports/evidence/PLAN-0021/r1/real_qa_comparison.json', 'L8/L9 QA coverage and bit-oracle readback'),
    3: ('Reports/evidence/PLAN-0021/r1/fao_real_readback.json', 'L9 full-raster FAO numeric and mask parity'),
    4: ('Reports/evidence/PLAN-0021/r1/scientific_methods_initial_matrix.csv', 'Initial method formulas/statuses recorded'),
    5: ('Reports/evidence/PLAN-0021/r1/ndvi_green.txt', 'Shared base NDVI edge fixture passed'),
    6: ('Reports/evidence/PLAN-0021/r1/fingerprint_green.txt', 'QA policy fingerprint distinction passed'),
    7: ('Reports/evidence/PLAN-0021/r1/headless_fao_final.txt', '212 headless tests passed'),
    8: ('Reports/evidence/PLAN-0021/r1/native_qgis_fao.txt', '12 QGIS native fixture tests passed; Pro unavailable'),
    9: ('Reports/evidence/PLAN-0021/r1/support_matrix_initial.csv', 'Bounded sensor/product/method/host statuses'),
    10: ('Reports/evidence/PLAN-0021/r1/fao_real_readback.json', 'Real L9 arithmetic readback distinct from field truth'),
    11: ('Reports/evidence/PLAN-0021/r1/headless_fao_final.txt', 'Existing and new headless regressions passed'),
    12: ('Reports/evidence/PLAN-0021/r1/structure_fao.txt', 'Bilingual package structure checked'),
}
criteria = []
for i, statement in enumerate(statements):
    reference, observed = refs[i]
    criteria.append(dict(id=f'AC{i+1:02d}', statement=statement, status='partial',
                         reason=reasons[i], evidence=[dict(type='artifact_readback',
                         reference=reference, observed=observed, result='pass', revision='r1')]))
plan = dict(request_id=REQUEST, revision='r1', source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
            tasks=[dict(id='PLAN-0021', acceptance_criteria=statements)])
report = dict(schema_version='1.0', request_id=REQUEST, task_id='PLAN-0021', revision='r1',
              overall_status='partial', review_mode='SELF_REVIEW', criteria=criteria)
for name, value in [('acceptance_plan_r1.json', plan), ('doneproof_r1.json', report)]:
    target = OUT / name
    if target.exists():
        raise FileExistsError(target)
    target.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f'Captured {len(statements)} original criteria; overall PARTIAL; source SHA256 {plan["source_sha256"]}')
