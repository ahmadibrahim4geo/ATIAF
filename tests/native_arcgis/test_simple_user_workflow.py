"""Pro native GP under -s reproduces isolated imports, then exercises the toolbox."""
from pathlib import Path
import sys,tempfile,unittest,json,os,subprocess,importlib.util
import faulthandler
faulthandler.enable();faulthandler.dump_traceback_later(60,repeat=True)
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'tests')]
print('Loading ArcPy for isolated native verification',flush=True)
import arcpy


class SimplePro(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        arcpy.ImportToolbox(str(ROOT/'ArcGIS Pro Tools/ATIAF.pyt'))
        arcpy.GetParameterInfo('GeologicalColorCompositesTool_atiaf')  # ImportToolbox is lazy.
        print(json.dumps(dict(executable=sys.executable,isolated_user_site=bool(sys.flags.no_user_site),
            caller_rasterio_available=importlib.util.find_spec('rasterio') is not None)),flush=True)
    def test_basic_recipes_both_languages_and_valid_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            # Build/read fixtures in a distinct normal child. The isolated GP caller does NOT
            # add user-site paths itself: successful GP execution must use toolbox bootstrap.
            code="import sys;sys.path.insert(0,sys.argv[1]);from workflow_fixture import make_scene;make_scene(sys.argv[2])"
            subprocess.run([sys.executable,'-c',code,str(ROOT/'tests'),tmp],check=True)
            scene=Path(tmp)/'scene'
            for lang in ('en','ar'):
                arcpy.ImportToolbox(str(ROOT/'ArcGIS Pro Tools'/('ATIAF_AR.pyt' if lang=='ar' else 'ATIAF.pyt')))
                alias='atiaf_ar' if lang=='ar' else 'atiaf'
                params=arcpy.GetParameterInfo('GeologicalColorCompositesTool_'+alias)
                self.assertEqual(params[-1].name,'output_folder')
                self.assertIn('geological_preset',[p.name for p in params])
                self.assertFalse(any(p.name in ('preview_only','display_mode','direct_channels') for p in params))
                for recipe in ('AUTO','L89_CRC1'):
                    out=Path(tmp)/(lang+recipe);out.mkdir()
                    tool=getattr(arcpy,alias)
                    # Pass localized display label for Pro's native enum.
                    from atiaf_core.ui_schema import fields
                    choices=fields('geological_composites')[0]['choices']
                    chosen=next(c[2 if lang=='ar' else 1] for c in choices if c[0]==recipe)
                    tool.GeologicalColorCompositesTool(input_folder=str(scene),output_folder=str(out),study_area_name='Native',geological_preset=chosen)
                    paths=list(out.rglob('*.tif'));self.assertEqual(len(paths),1)
                    code="import sys,rasterio,numpy as np;d=rasterio.open(sys.argv[1]);assert d.count==3 and d.crs.to_epsg()==32636;np.testing.assert_allclose(d.read()[:,2,2],[.185,.5000125,.13],rtol=1e-5) if sys.argv[2]=='AUTO' else None;d.close()"
                    subprocess.run([sys.executable,'-c',code,str(paths[0]),recipe],check=True)
                    self.assertFalse(list(out.rglob('*.preview.html')))
    def test_seven_tools_study_name_and_output_last(self):
        arcpy.ImportToolbox(str(ROOT/'ArcGIS Pro Tools/ATIAF.pyt'))
        for name in ('SpectralIndicesTool','SurfaceTemperatureTool','ThermalUrbanTool','EnvironmentalDroughtTool','GeologicalAnalysisTool','TemporalChangeTool','GeologicalColorCompositesTool'):
            params=arcpy.GetParameterInfo(name+'_atiaf')
            self.assertIn('study_area_name',[p.name for p in params]);self.assertEqual(params[-1].name,'output_folder')


if __name__=='__main__':unittest.main(verbosity=2)
