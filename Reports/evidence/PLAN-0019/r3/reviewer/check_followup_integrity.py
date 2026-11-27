"""Fresh-process independent checks of review-requested QA and companion safety."""
from pathlib import Path
import sys,tempfile,json,time,uuid
import numpy as np
import rasterio
ROOT=Path(__file__).resolve().parents[5]
while not (ROOT/'AGENTS.md').is_file():ROOT=ROOT.parent
sys.path[:0]=[str(ROOT),str(ROOT/'tests')]
from atiaf_core.raster.masks import QualityMaskEngine
from atiaf_core.workflow import run_tool
from atiaf_core.basic_composites import basic_request
from workflow_fixture import make_scene

destination=Path(__file__).parent/('followup_'+time.strftime('%Y%m%d_%H%M%S')+'_'+uuid.uuid4().hex[:5]);destination.mkdir()
q=np.array([0,3<<14,2<<14,3<<12,2<<10,1],dtype='uint16')
actual=QualityMaskEngine.clear_for_schema(q,'BQA_PRECOLLECTION','Cloud_Only_Arid')
np.testing.assert_array_equal(actual,[True,False,False,True,False,False])
legacy=ROOT/'Testing Data/LC81760392014234LGN00'
counts=dict(pixels=0,arid_clear=0,strict_clear=0,arid_oracle_mismatch=0,strict_oracle_mismatch=0,flagged_cloud_retained=0)
with rasterio.open(next(legacy.glob('*_BQA.TIF'))) as ds:
    for _,win in ds.block_windows(1):
        raw=ds.read(1,window=win);base=(raw&7)==0
        arid=base&(((raw>>10)&3)<2)&(((raw>>14)&3)<2)
        strict=arid&(((raw>>12)&3)<2)
        a=QualityMaskEngine.clear_for_schema(raw,'BQA_PRECOLLECTION','Cloud_Only_Arid')
        s=QualityMaskEngine.clear_for_schema(raw,'BQA_PRECOLLECTION','Full_Strict')
        counts['pixels']+=raw.size;counts['arid_clear']+=int(a.sum());counts['strict_clear']+=int(s.sum())
        counts['arid_oracle_mismatch']+=int(np.count_nonzero(a!=arid));counts['strict_oracle_mismatch']+=int(np.count_nonzero(s!=strict))
        counts['flagged_cloud_retained']+=int(np.count_nonzero(a&(((raw>>14)&3)>=2)))
assert counts['arid_oracle_mismatch']==counts['strict_oracle_mismatch']==counts['flagged_cloud_retained']==0

with tempfile.TemporaryDirectory(dir=destination) as tmp:
    tmp=Path(tmp);scene=make_scene(tmp/'input')
    out=tmp/'outputs'
    base=out/scene.name/'Results/Geological_Color_Composites/Direct_RGB/L89_753'
    old=base/'Metadata'/'Orphan_753_20230520.json';old.parent.mkdir(parents=True)
    marker=b'{"reviewer":"pre-existing orphaned metadata; preserve me"}'
    old.write_bytes(marker)
    selected,opts=basic_request(dict(study_area_name='Orphan'))
    result=run_tool('geological_composites',scene,selected,options=opts,output_folder=out)
    preserved=old.read_bytes()==marker
    outcome=dict(orphaned_metadata_preserved=preserved,result_basename=Path(result['OUTPUT_RASTERS'][0]).name,
        before_sha256=__import__('hashlib').sha256(marker).hexdigest(),after_sha256=__import__('hashlib').sha256(old.read_bytes()).hexdigest())

payload=dict(legacy_arid_literal_fixture_pass=True,legacy_full_qa_oracle=counts,orphan_metadata_test=outcome)
(destination/'followup.json').write_text(json.dumps(payload,indent=2),'utf-8')
print(json.dumps(payload,indent=2));print('EVIDENCE',destination)
