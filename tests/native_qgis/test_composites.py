"""Actual bilingual QGIS simple recipe controls, output and queued RGB renderer."""
from pathlib import Path
import sys,tempfile,unittest,os
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'QGIS Tools'),str(ROOT/'tests')]
from qgis.core import QgsApplication,QgsProcessingContext,QgsProcessingFeedback,QgsProject
from qgis.PyQt.QtWidgets import QMainWindow
from qgis.gui import QgsMessageBar
import numpy as np,rasterio
from workflow_fixture import make_scene
from atiaf.algorithms.geological_composites import GeologicalCompositesAlgorithm
from atiaf_core.ui_schema import fields


class NativeSimpleComposites(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QgsApplication([],False);cls.app.initQgis()
        sys.path.insert(0,str(Path(QgsApplication.prefixPath())/'python'/'plugins'))
        from qgis.PyQt.QtGui import QFontDatabase,QFont
        font=Path('C:/Windows/Fonts/tahoma.ttf')
        if font.is_file():
            families=QFontDatabase.applicationFontFamilies(QFontDatabase.addApplicationFont(str(font)))
            if families:cls.app.setFont(QFont(families[0],10))
    @classmethod
    def tearDownClass(cls):cls.app.exitQgis()
    def setUp(self):self.temp=tempfile.TemporaryDirectory();self.scene=make_scene(self.temp.name)
    def tearDown(self):self.temp.cleanup()
    def algorithm(self,lang):
        a=GeologicalCompositesAlgorithm();a.language=lang;a.initAlgorithm();return a
    def test_recipes_native_both_languages_and_queued_rgb(self):
        choices=fields('geological_composites')[0]['choices']
        for lang in ('en','ar'):
            for recipe in ('AUTO','L89_CRC1'):
                a=self.algorithm(lang);context=QgsProcessingContext();feedback=QgsProcessingFeedback();project=QgsProject();context.setProject(project)
                params=dict(INPUT_FOLDER=str(self.scene),OUTPUT_FOLDER=str(Path(self.temp.name)/(lang+recipe)),
                    geological_preset=next(i for i,c in enumerate(choices) if c[0]==recipe),ADD_TO_MAP=True,STUDY_AREA_NAME='Native')
                valid,message=a.checkParameterValues(params,context);self.assertTrue(valid,message)
                result=a.processAlgorithm(params,context,feedback);self.assertEqual(len(result['OUTPUT_RASTERS']),1)
                self.assertEqual(result['DISPLAY_RASTERS'],[]);self.assertEqual(result['PREVIEWS'],[])
                with rasterio.open(result['OUTPUT_RASTERS'][0]) as ds:
                    self.assertEqual(ds.count,3)
                    if recipe=='AUTO':np.testing.assert_allclose(ds.read()[:,2,2],[.185,.5000125,.13],rtol=1e-5)
                a.postProcessAlgorithm(context,feedback)
                for _ in range(8):QgsApplication.processEvents()
                self.assertEqual(len(project.mapLayers()),1)
                for layer in project.mapLayers().values():self.assertEqual(layer.renderer().type(),'multibandcolor')
                project.clear()
    def test_simple_panel_has_no_enhancement_or_preview_controls(self):
        class Parent(QMainWindow):
            def __init__(self):super().__init__();self.bar=QgsMessageBar(self)
            def messageBar(self):return self.bar
        for lang in ('en','ar'):
            parent=Parent();a=self.algorithm(lang);panel=a.createCustomParametersWidget(parent)
            self.assertFalse(hasattr(panel,'_preview_button'))
            names=[p.name() for p in a.parameterDefinitions()]
            self.assertIn('geological_preset',names);self.assertNotIn('display_mode',names);self.assertNotIn('preview_only',names)
            self.assertEqual(names[-1],'OUTPUT_FOLDER')
            parent.setCentralWidget(panel);parent.resize(1000,900);parent.show();QgsApplication.processEvents()
            destination=os.environ.get('ATIAF_TEST_EVIDENCE_DIR')
            if destination:
                p=Path(destination);p.mkdir(parents=True,exist_ok=True);panel.grab().save(str(p/f'simple_panel_{lang}.png'))
            parent.close();parent.deleteLater();QgsApplication.processEvents()


if __name__=='__main__':unittest.main(verbosity=2)
