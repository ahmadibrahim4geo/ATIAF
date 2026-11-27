"""Independent companion reuse/explicit QA-mode verification; private fixture only."""
import hashlib,json,sys,time,uuid
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[5]
while not (ROOT/'AGENTS.md').is_file():ROOT=ROOT.parent
sys.path[:0]=[str(ROOT),str(ROOT/'tests')]
from workflow_fixture import make_scene
from atiaf_core.workflow import run_tool
from atiaf_core.basic_composites import basic_request
from atiaf_core.composites.engine import _compute
from atiaf_core.execution_context import RUN_OPTIONS
from atiaf_core.composites.registry import PRESETS

folder=Path(__file__).parent/('companions_'+time.strftime('%Y%m%d_%H%M%S')+'_'+uuid.uuid4().hex[:5]);folder.mkdir()
scene=make_scene(folder/'fixture_input')
selected,opts=basic_request(dict(study_area_name='Reuse'))
first=run_tool('geological_composites',scene,selected,options=opts,output_folder=folder/'outputs')
files=list((folder/'outputs').rglob('Metadata/*.json'))+list((folder/'outputs').rglob('QA_Reports/*.json'))
before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
second=run_tool('geological_composites',scene,selected,options=opts,output_folder=folder/'outputs')
after={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in before}
assert before==after and first['OUTPUT_RASTERS']!=second['OUTPUT_RASTERS']
assert len(list((folder/'outputs').rglob('QA_Reports/*.json')))==2
plan={'assets':{k:dict(scale=1.,offset=0.) for k in ('B7','B5','B3')},'preset':{'channels':['B7','B5','B3']},'epsilon':1e-8}
q=np.array([[0,3<<14,3<<12,2<<10,1]],dtype='uint16')
blocks={k:np.ones(q.shape,dtype='float32') for k in plan['assets']};blocks['__LEGACY_BQA']=q
token=RUN_OPTIONS.set({'user_options':{'qa_mask_mode':'None'}})
try: actual=np.all(np.isfinite(_compute(plan,blocks)),axis=0)
finally:RUN_OPTIONS.reset(token)
expected=np.array([[True,True,True,True,False]])
payload=dict(companion_reuse_preserved=before==after,first=first['OUTPUT_RASTERS'],second=second['OUTPUT_RASTERS'],hashes=before,
    explicit_none_legacy_decode=dict(raw=q.tolist(),actual=actual.tolist(),expected=expected.tolist(),passed=bool(np.array_equal(actual,expected))),
    preset_arabic_labels={p['id']:p['ar'] for p in PRESETS})
(folder/'checks.json').write_text(json.dumps(payload,indent=2,ensure_ascii=False),'utf-8')
print(json.dumps({k:v for k,v in payload.items() if k!='preset_arabic_labels'},indent=2));print('EVIDENCE',folder)
