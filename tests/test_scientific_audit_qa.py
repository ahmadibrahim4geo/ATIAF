"""PLAN-0021: independent QA truth-table expectations for hard-invalid data.

Landsat C2 bit assignments follow the USGS Collection 2 QA band guide.
"""

import unittest
import tempfile
import json
from pathlib import Path

import numpy as np
import rasterio

from atiaf_core.raster.masks import QualityMaskEngine as Q
from atiaf_core.workflow import run_tool, discover, unavailable_reason
from workflow_fixture import make_scene


class ScientificAuditQATests(unittest.TestCase):
    def test_water_protection_never_revives_fill_snow_or_cloud(self):
        water = 1 << 7
        qa = np.array([
            water,
            water | (1 << 0),  # Fill is structural invalidity.
            water | (1 << 5),  # Snow remains excluded under this policy.
            water | (1 << 3),  # Cloud remains excluded.
            water | (1 << 4),  # Only shadow is relaxed over water.
            water | (1 << 1),  # Only dilation is relaxed over water.
        ], dtype=np.uint16)
        expected = [True, False, False, False, True, True]
        np.testing.assert_array_equal(Q.clear_for_schema(qa, 'QA_PIXEL', 'Water_Protected'), expected)

    def test_none_mode_still_rejects_structural_invalidity(self):
        np.testing.assert_array_equal(
            Q.clear_for_schema(np.array([0, 1, 2], dtype=np.uint16), 'QA_RADSAT', 'None'),
            [True, False, False],
        )
        np.testing.assert_array_equal(
            Q.clear_for_schema(np.array([0, 1, 6, 8], dtype=np.uint8), 'SCL', 'None'),
            [False, False, True, True],
        )
        np.testing.assert_array_equal(
            Q.clear_for_schema(np.array([0, 1, 128], dtype=np.uint16), 'QA_PIXEL', 'None'),
            [True, False, True],
        )

    def test_strict_mode_masks_c2_quality_flags(self):
        qa = np.array([0, 1, 2, 4, 8, 16, 32, 128], dtype=np.uint16)
        np.testing.assert_array_equal(
            Q.clear_for_schema(qa, 'QA_PIXEL', 'Full_Strict'),
            [True, False, False, False, False, False, False, True],
        )

    def test_workflow_default_and_disabled_optional_qa_preserve_hard_invalid(self):
        with tempfile.TemporaryDirectory() as folder:
            scene = make_scene(folder)
            strict = run_tool('spectral_indices', scene, ['NDVI'])
            relaxed = run_tool('spectral_indices', scene, ['NDVI'], apply_qa=False)
            with rasterio.open(strict['OUTPUT_RASTERS'][0]) as a, rasterio.open(relaxed['OUTPUT_RASTERS'][0]) as b:
                av, bv = a.read(1), b.read(1)
                self.assertEqual(av[0, 0], a.nodata)  # cloud under conservative default
                self.assertNotEqual(bv[0, 0], b.nodata)  # optional cloud mask disabled
                self.assertEqual(bv[0, 1], b.nodata)  # saturation remains invalid
                self.assertEqual(bv[0, 2], b.nodata)  # source DN fill remains invalid

    def test_fingerprint_changes_with_quality_policy(self):
        with tempfile.TemporaryDirectory() as folder:
            scene = make_scene(folder)
            def fingerprint(mode):
                result = run_tool('spectral_indices', scene, ['NDVI'], options={'qa_mask_mode': mode})
                manifest = json.loads((Path(result['RUN_MANIFESTS'][0]) / 'Processing_Manifest.json').read_text('utf-8'))
                return manifest['output_products'][0]['fingerprint']
            strict = fingerprint('Full_Strict')
            self.assertEqual(strict, fingerprint('Full_Strict'))
            self.assertNotEqual(strict, fingerprint('Cloud_Only_Arid'))

    def test_ambiguous_salinity_formula_is_gated_without_rewriting_legacy(self):
        with tempfile.TemporaryDirectory() as folder:
            scene = make_scene(folder)
            identified = discover(scene)[0]
            reason = unavailable_reason('spectral_indices', 'NDSI_SALINITY', identified)
            self.assertIn('unverified formula', reason.lower())
            with self.assertRaisesRegex(ValueError, 'NDSI_SALINITY.*unverified formula'):
                run_tool('spectral_indices', scene, ['NDSI_SALINITY'])
            with self.assertRaisesRegex(ValueError, 'NDSI_SALINITY.*معادلة غير موثقة'):
                run_tool('spectral_indices', scene, ['NDSI_SALINITY'], language='ar')

    def test_thermal_base_ndvi_uses_the_shared_formula(self):
        from atiaf_core.discovery.models import BandRole
        from atiaf_core.indices.registry import calc_ndvi
        from atiaf_core.temperature.ndvi_retrieval import calculate_ndvi
        with tempfile.TemporaryDirectory() as folder:
            scene = discover(make_scene(folder))[0]
            for role in (BandRole.RED, BandRole.NIR):
                asset = scene.bands[role]
                asset.scale_factor, asset.offset, asset.nodata = 1.0, 0.0, -9999.0
                asset.valid_min, asset.valid_max = None, None
            red = np.array([[0.0, 0.0, 0.2]], dtype=np.float32)
            nir = np.array([[1e-9, 0.0, 0.4]], dtype=np.float32)
            expected = calc_ndvi({BandRole.RED: red, BandRole.NIR: nir})
            actual = calculate_ndvi({'red': red, 'nir': nir}, scene)
            np.testing.assert_array_equal(np.isnan(actual), np.isnan(expected))
            np.testing.assert_allclose(actual[np.isfinite(expected)], expected[np.isfinite(expected)])

    def test_fao_salinity_proxy_has_new_id_and_independent_numeric_oracle(self):
        from atiaf_core.discovery.models import BandRole
        from atiaf_core.indices.registry import INDEX_CATALOG
        definition = INDEX_CATALOG['NDSI_SALINITY_FAO_V1']
        red = np.array([0.2, 0.0, -0.1], dtype=np.float32)
        nir = np.array([0.4, 0.0, 0.3], dtype=np.float32)
        swir = np.array([0.9, 0.9, 0.9], dtype=np.float32)
        result = definition.compute_fn({BandRole.RED: red, BandRole.NIR: nir, BandRole.SWIR_1: swir})
        self.assertAlmostEqual(float(result[0]), -1.0 / 3.0, places=6)
        self.assertTrue(np.isnan(result[1]))
        self.assertTrue(np.isnan(result[2]))
        self.assertEqual(definition.required_roles, [BandRole.RED, BandRole.NIR])

    def test_fao_salinity_proxy_runs_only_on_eligible_surface_reflectance(self):
        with tempfile.TemporaryDirectory() as folder:
            eligible = make_scene(folder, name='eligible', platform=8)
            result = run_tool('spectral_indices', eligible, ['NDSI_SALINITY_FAO_V1'])
            with rasterio.open(result['OUTPUT_RASTERS'][0]) as ds:
                self.assertAlmostEqual(float(ds.read(1)[2, 2]), -2.0 / 3.0, places=3)
            ineligible = make_scene(folder, name='ineligible', platform=7)
            with self.assertRaisesRegex(ValueError, 'Landsat 8/9'):
                run_tool('spectral_indices', ineligible, ['NDSI_SALINITY_FAO_V1'])


if __name__ == '__main__':
    unittest.main()
