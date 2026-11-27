"""Parent corroboration of reviewer receipts, artifact readback, source and package identity."""
from pathlib import Path
import json,hashlib,csv,sys
import numpy as np
import rasterio
ROOT=Path(__file__).resolve().parents[4];E=Path(__file__).parent
sys.path.insert(0,str(ROOT))
from atiaf_core import __version__
from atiaf_core.composites.registry import PRESETS
review_dir=E/'reviewer/review_20261122_155038_afb415'
review=json.loads((review_dir/'review_results.json').read_text('utf-8'))
assert review['status']=='pass' and not review['failures'] and len(review['results'])==9
for name,old in review['source_files_before'].items():
    st=Path(name).stat();assert {'size':st.st_size,'mtime_ns':st.st_mtime_ns}==old,name
for name,sha in review['metadata_hashes'].items():assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sha
products=[]
for item in review['results']:
    path=Path(item['path']);sample_csv=review_dir/(path.stem+'_'+item['kind']+'_pixels.csv')
    with rasterio.open(path) as ds:
        assert ds.crs.to_string()==item['grid']['crs'] and ds.count==item['channels']
        assert ds.width==item['grid']['width'] and ds.height==item['grid']['height']
        count=0
        with sample_csv.open(encoding='utf-8') as src:
            for row in csv.DictReader(src):
                value=ds.read(int(row['channel']),window=((int(row['row']),int(row['row'])+1),(int(row['column']),int(row['column'])+1)))[0,0]
                assert float(value)==float(row['saved']);count+=1
    if item['kind']=='DIRECT':
        metadata=path.parent.parent/'Metadata'/(path.stem+'.json')
        doc=json.loads(metadata.read_text('utf-8'))
        assert doc['preset']['ar']==next(p['ar'] for p in PRESETS if p['id']=='L89_753')
    products.append(dict(path=str(path),kind=item['kind'],csv_values_reopened=count,
        independent_stable_samples=item['stable_native_samples'],max_abs_error=item['max_abs_error'],
        full_rgb_mask_mismatch=item['full_rgb_source_mask_disagreement_pixels']))
follow=json.loads((E/'reviewer/followup_20261122_155611_2851d/followup.json').read_text('utf-8'))
assert follow['orphan_metadata_test']['orphaned_metadata_preserved']
assert follow['legacy_full_qa_oracle']['flagged_cloud_retained']==0
source=ROOT/'Development_Plans/Source_Archive/SOURCE-0019_ATYAF_Legacy_Imagery_and_Geological_Outputs_Audit_Plan.md'
sha=hashlib.sha256(source.read_bytes()).hexdigest().upper()
assert sha=='3A00DBDEECEF2412DD2789FF0132D9C567F5250E29942C17D9A9233BE17721F3'
assert not (ROOT/'ATYAF_Legacy_Imagery_and_Geological_Outputs_Audit_Plan.md').exists()
packages={}
for p in [ROOT/f'QGIS Tools/Distribution/ATIAF-QGIS-{__version__}.zip',ROOT/f'dist/atiaf-{__version__}-py3-none-any.whl']:
    packages[str(p)]=dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
code={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for folder in ('atiaf_core','ArcGIS Pro Tools','QGIS Tools/atiaf')
      for p in (ROOT/folder).rglob('*') if p.is_file() and p.suffix in ('.py','.pyt','.json','.txt') and '__pycache__' not in p.parts}
receipt=dict(status='pass',version=__version__,source_current_stat_and_mtl_hash_unchanged=True,
    utf8_arabic_metadata_matches_registry=True,products=products,reviewer_followup=follow,
    original_plan_sha256=sha,plan_remains_active=True,packages=packages,final_source_sha256=code,
    reviewer_handoff_limit='Independent agent saved executable checks/JSON/CSV but hit usage limit before narrative REVIEW.md; parent inspected and corroborated saved receipts without fabricating an agent sign-off.')
(E/'parent_corroboration.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n','utf-8')
print('PASS: nine real products reopened; CSV values, metadata UTF8, original source stats/MTL hashes, plan source SHA and packages corroborated')
for r in products:print(Path(r['path']).name,r['independent_stable_samples'],max(r['max_abs_error']))
