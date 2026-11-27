"""User-facing simplification and independent provenance/numeric regressions."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import tempfile,unittest,json
from unittest.mock import patch
import numpy as np
import rasterio
from workflow_fixture import make_scene
from atiaf_core.workflow import run_tool,discover
from atiaf_core.basic_composites import basic_request
from atiaf_core.ui_schema import fields,field_active
from atiaf_core.temperature.ndvi_retrieval import resolved_options,validate
from atiaf_core.raster.safe_io import commit_new_file


class SimpleUserWorkflow(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name);self.scene=make_scene(self.root)
    def tearDown(self): self.temp.cleanup()
    def test_only_ready_recipe_no_enhancement_fields(self):
        self.assertEqual([s['name'] for s in fields('geological_composites')],['geological_preset'])
        selected,opts=basic_request({'geological_preset':'L89_CRC1'})
        self.assertEqual(selected,['L89_CRC1']);self.assertTrue(opts['basic_output']);self.assertFalse(opts['save_display'])
    def test_basic_output_never_samples_or_generates_enhancement(self):
        selected,opts=basic_request({'study_area_name':'Fayoum'})
        with patch('atiaf_core.composites.render.raster_sample',side_effect=AssertionError('No enhanced previews')):
            result=run_tool('geological_composites',self.scene,selected,options=opts)
        self.assertEqual(result['DISPLAY_RASTERS'],[]);self.assertEqual(result['PREVIEWS'],[])
        path=Path(result['OUTPUT_RASTERS'][0]);self.assertEqual(path.name,'Fayoum_753_20230520.tif')
        self.assertFalse((path.parent.parent/'Display').exists())
        meta=json.loads(next((path.parent.parent/'Metadata').glob('*.json')).read_text('utf-8'))
        self.assertEqual(meta['display']['enhancement'],'none');self.assertEqual(meta['actual_satellite'],'Landsat 8')
        from atiaf_core.composites.registry import PRESETS
        self.assertEqual(meta['preset']['ar'],next(p['ar'] for p in PRESETS if p['id']=='L89_753'))
    def test_basic_core_default_and_preserve_calibrated_negative_values(self):
        band=next(self.scene.glob('*_SR_B7.TIF'))
        with rasterio.open(band,'r+') as ds:
            raw=ds.read(1);raw[2,2]=1;ds.write(raw,1)
        result=run_tool('geological_composites',self.scene,['DIRECT_RGB'])
        self.assertEqual(result['DISPLAY_RASTERS'],[])
        with rasterio.open(result['OUTPUT_RASTERS'][0]) as ds:
            self.assertAlmostEqual(float(ds.read(1)[2,2]),1*.0000275-.2,places=6)
    def test_no_fabricated_atmosphere_or_platform_planck_constants(self):
        scene=discover(self.scene)[0]
        scene.metadata.calibration_fields['THERMAL']={'K1':123.,'K2':456.}
        result=resolved_options({'planck_k1':None,'vegetation_index':'NDVI'},scene)
        self.assertEqual(result['planck_k1'],123);self.assertEqual(result['planck_k2'],456)
        self.assertNotIn('transmittance',result);self.assertNotIn('radiance_file',result) # official Kelvin is not radiance
        with self.assertRaises(ValueError): validate({'ndvi_assisted':True},scene)
        with self.assertRaisesRegex(ValueError,'vegetation index'): resolved_options({'vegetation_index':'EVI'},scene)
    def test_advanced_controls_follow_both_toggles(self):
        spec=next(s for s in fields('surface_temperature') if s['name']=='ndvi_file')
        self.assertFalse(field_active(spec,{'ndvi_assisted':False,'thermal_advanced':True}))
        self.assertFalse(field_active(spec,{'ndvi_assisted':True,'thermal_advanced':False}))
        self.assertTrue(field_active(spec,{'ndvi_assisted':True,'thermal_advanced':True}))
    def test_auto_ndvi_saved_and_actually_used_in_temperature(self):
        from test_consolidated_changes import ConsolidatedChanges
        fixture=ConsolidatedChanges();fixture.setUp()
        try:
            opts,_=fixture.thermal();opts.pop('ndvi_file')
            result=run_tool('surface_temperature',fixture.scene,['LST'],options=opts)
            self.assertEqual(len(result['OUTPUT_RASTERS']),2)
            ndvi=next(Path(p) for p in result['OUTPUT_RASTERS'] if 'Vegetation' in Path(p).parts)
            ordinary=run_tool('spectral_indices',fixture.scene,['NDVI'])
            with rasterio.open(ndvi) as a,rasterio.open(ordinary['OUTPUT_RASTERS'][0]) as b:
                np.testing.assert_array_equal(a.read(),b.read())
                value=float(a.read(1)[2,2])
            with rasterio.open(opts['radiance_file']) as ds: radiance=float(ds.read(1)[2,2])
            pv=np.clip((value-opts['ndvi_soil'])/(opts['ndvi_vegetation']-opts['ndvi_soil']),0,1)**2
            emissivity=opts['emissivity_soil']*(1-pv)+opts['emissivity_vegetation']*pv
            surface=(radiance-opts['upwelling']-opts['transmittance']*(1-emissivity)*opts['downwelling'])/(opts['transmittance']*emissivity)
            expected=opts['planck_k2']/np.log1p(opts['planck_k1']/surface)-273.15
            with rasterio.open(result['OUTPUT_RASTERS'][0]) as ds:self.assertAlmostEqual(float(ds.read(1)[2,2]),expected,places=3)
        finally:fixture.tearDown()
    def test_unchanged_sidecars_and_short_versions(self):
        chosen,opts=basic_request({'study_area_name':'Fayoum'})
        a=run_tool('geological_composites',self.scene,chosen,options=opts)
        raster=Path(a['OUTPUT_RASTERS'][0]);meta=next((raster.parent.parent/'Metadata').glob('*.json'));before=meta.read_bytes()
        b=run_tool('geological_composites',self.scene,chosen,options=opts)
        self.assertEqual(Path(b['OUTPUT_RASTERS'][0]).name,'Fayoum_753_20230520_v02.tif')
        self.assertEqual(meta.read_bytes(),before);self.assertEqual(len(list(meta.parent.glob('*.json'))),2)
    def test_atomic_commit_never_overwrites_a_competing_writer(self):
        a=self.root/'a';b=self.root/'b';out=self.root/'result';a.write_bytes(b'first');b.write_bytes(b'second')
        def commit(path):
            try:commit_new_file(path,out);return 'written'
            except FileExistsError:return 'preserved'
        with ThreadPoolExecutor(2) as pool: outcomes=list(pool.map(commit,[a,b]))
        self.assertEqual(sorted(outcomes),['preserved','written']);self.assertIn(out.read_bytes(),[b'first',b'second'])
    def test_orphan_metadata_preserved_even_when_raster_absent(self):
        selected,opts=basic_request({'study_area_name':'Orphan'})
        out=self.scene/'Results/Geological_Color_Composites/Direct_RGB/L89_753/Metadata'
        out.mkdir(parents=True);old=out/'Orphan_753_20230520.json';old.write_bytes(b'original metadata')
        result=run_tool('geological_composites',self.scene,selected,options=opts)
        self.assertEqual(old.read_bytes(),b'original metadata')
        self.assertEqual(Path(result['OUTPUT_RASTERS'][0]).name,'Orphan_753_20230520_v02.tif')
    def test_legacy_arid_mode_still_excludes_confident_clouds(self):
        from atiaf_core.raster.masks import QualityMaskEngine as Q
        qa=np.array([0,2<<14,3<<14,2<<10,2<<12,1],dtype='uint16')
        np.testing.assert_array_equal(Q.clear_for_schema(qa,'BQA_PRECOLLECTION','Cloud_Only_Arid'),[True,False,False,False,True,False])
        np.testing.assert_array_equal(Q.clear_for_schema(qa,'BQA_PRECOLLECTION','Full_Strict'),[True,False,False,False,False,False])
    def test_legacy_composite_none_mask_uses_shared_decoder(self):
        from atiaf_core.composites.engine import _compute
        from atiaf_core.execution_context import RUN_OPTIONS
        plan={'assets':{'B7':{'scale':1.,'offset':0.}},'preset':{'channels':['B7','B7','B7']},'epsilon':1e-6}
        blocks={'B7':np.ones((1,2),dtype='uint16'),'__LEGACY_BQA':np.array([[0,3<<14]],dtype='uint16')}
        token=RUN_OPTIONS.set({'qa_mask_mode':'None'})
        try:self.assertTrue(np.isfinite(_compute(plan,blocks)).all())
        finally:RUN_OPTIONS.reset(token)
        token=RUN_OPTIONS.set({'qa_mask_mode':'Cloud_Only_Arid'})
        try:self.assertTrue(np.isnan(_compute(plan,blocks)[:,:,1]).all())
        finally:RUN_OPTIONS.reset(token)


if __name__=='__main__':unittest.main()
