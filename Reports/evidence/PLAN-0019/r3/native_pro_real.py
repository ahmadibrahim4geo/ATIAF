"""Actual ArcPy GP on supplied legacy folder; output readback by a normal child."""
from pathlib import Path
import sys,json,subprocess,uuid
ROOT=Path(__file__).resolve().parents[4]
import arcpy
source=ROOT/'Testing Data/LC81760392014234LGN00'
out=ROOT/'Testing Results/PLAN-0019_r3'/('native_pro_'+uuid.uuid4().hex[:8]);out.mkdir()
arcpy.ImportToolbox(str(ROOT/'ArcGIS Pro Tools/ATIAF.pyt'))
qa='Full Strict (Clouds, Cirrus, Shadows)'  # Match the independent reference's explicit QA setting.
arcpy.atiaf.GeologicalColorCompositesTool(input_folder=str(source),output_folder=str(out),study_area_name='ProLegacy',qa_mask_mode=qa)
arcpy.atiaf.GeologicalAnalysisTool(input_folder=str(source),output_folder=str(out),study_area_name='ProLegacy',calc_IRON_OXIDE=True,allow_toa=True,qa_mask_mode=qa)
paths=list(out.rglob('*.tif'));assert len(paths)==2
code='''import sys,json,rasterio,numpy as np
from pathlib import Path
root=Path(sys.argv[1]);evidence=Path(sys.argv[2]);rows=[]
review=json.loads((evidence/'reviewer/review_20261122_155038_afb415/review_results.json').read_text('utf-8'))
for path in root.rglob('*.tif'):
 kind='DIRECT' if '_753_' in path.name else 'IRON'
 ref=next(r for r in review['results'] if r['kind']==kind and r['scene']=='LC81760392014234LGN00')
 with rasterio.open(path) as actual,rasterio.open(ref['path']) as expected:
  assert (actual.crs,actual.transform,actual.shape,actual.count)==(expected.crs,expected.transform,expected.shape,expected.count)
  for _,window in actual.block_windows(1):
   np.testing.assert_array_equal(actual.read(window=window),expected.read(window=window))
  rows.append(dict(path=str(path),kind=kind,full_pixel_parity=True,reference=ref['path'],crs=str(actual.crs),shape=actual.shape))
(evidence/'native_pro_real_readback.json').write_text(json.dumps(dict(status='pass',host=sys.executable,products=rows),indent=2),'utf-8')
print('PASS: native Pro full-pixel parity, RGB and Iron Oxide on actual legacy input')
'''
subprocess.run([sys.executable,'-c',code,str(out),str(Path(__file__).parent)],check=True)
print(arcpy.GetMessages())
