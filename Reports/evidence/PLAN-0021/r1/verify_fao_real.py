"""Run the versioned FAO Red/NIR proxy on local L9 SR, then audit every output pixel.

The independent oracle uses source DN, metadata scale/offset, source masks and
USGS QA bit expressions. It does not use ATIAF's index or QA calculation code.
This verifies arithmetic/raster parity, not field salinity accuracy.
"""

import json
from pathlib import Path

import numpy as np
import rasterio

from atiaf_core.discovery.models import BandRole
from atiaf_core.workflow import discover, run_tool


ROOT = Path(__file__).resolve().parents[4]
SCENE_DIR = ROOT / 'Testing Data' / 'LC09_L2SP_174043_20261105_20261110_02_T1'
DEST = ROOT / 'Testing Results' / 'PLAN-0021'
EVIDENCE = Path(__file__).with_name('fao_real_readback.json')


def main():
    if EVIDENCE.exists():
        raise FileExistsError(EVIDENCE)
    scene = discover(SCENE_DIR)[0]
    output = Path(run_tool('spectral_indices', SCENE_DIR, ['NDSI_SALINITY_FAO_V1'],
                           output_folder=DEST)['OUTPUT_RASTERS'][0])
    red_asset, nir_asset = scene.bands[BandRole.RED], scene.bands[BandRole.NIR]
    counts = dict(total=0, valid=0, invalid=0, mask_disagreements=0, numeric_disagreements=0)
    max_abs_error = 0.0
    with (rasterio.open(red_asset.file_path) as red_ds,
          rasterio.open(nir_asset.file_path) as nir_ds,
          rasterio.open(scene.quality_masks['QA_PIXEL'].file_path) as qa_ds,
          rasterio.open(scene.quality_masks['QA_RADSAT'].file_path) as sat_ds,
          rasterio.open(output) as out_ds):
        assert out_ds.crs == red_ds.crs and out_ds.transform == red_ds.transform
        assert out_ds.shape == red_ds.shape and out_ds.count == 1
        for _, window in out_ds.block_windows(1):
            red_raw = red_ds.read(1, window=window)
            nir_raw = nir_ds.read(1, window=window)
            qa = qa_ds.read(1, window=window)
            sat = sat_ds.read(1, window=window)
            observed = out_ds.read(1, window=window)
            red = red_raw.astype(np.float64) * red_asset.scale_factor + red_asset.offset
            nir = nir_raw.astype(np.float64) * nir_asset.scale_factor + nir_asset.offset
            denominator = red + nir
            valid = ((qa & 0b111111) == 0) & (sat == 0)
            valid &= (red_ds.read_masks(1, window=window) != 0)
            valid &= (nir_ds.read_masks(1, window=window) != 0)
            for raw, asset in ((red_raw, red_asset), (nir_raw, nir_asset)):
                if asset.nodata is not None:
                    valid &= raw != asset.nodata
                if asset.valid_min is not None:
                    valid &= raw >= asset.valid_min
                if asset.valid_max is not None:
                    valid &= raw <= asset.valid_max
            valid &= np.isfinite(red) & np.isfinite(nir) & (red >= 0) & (nir >= 0) & (denominator > 0)
            with np.errstate(divide='ignore', invalid='ignore'):
                expected = (red - nir) / denominator
            valid &= np.isfinite(expected) & (expected >= -1) & (expected <= 1)
            actual_valid = observed != out_ds.nodata
            counts['total'] += observed.size
            counts['valid'] += int(np.count_nonzero(valid))
            counts['invalid'] += int(np.count_nonzero(~valid))
            counts['mask_disagreements'] += int(np.count_nonzero(actual_valid != valid))
            compared = valid & actual_valid
            if np.any(compared):
                delta = np.abs(observed[compared].astype(np.float64) - expected[compared])
                max_abs_error = max(max_abs_error, float(np.max(delta)))
                tolerance = 1e-5 + 2e-5 * np.abs(expected[compared])
                counts['numeric_disagreements'] += int(np.count_nonzero(delta > tolerance))
    summary = dict(scene_id=scene.metadata.scene_id, method='NDSI_SALINITY_FAO_V1',
                   product_level=scene.metadata.product_level.value,
                   output_relative=str(output.relative_to(ROOT)).replace('\\', '/'),
                   crs=str(out_ds.crs), shape=list(out_ds.shape),
                   tolerance='1e-5 + 2e-5 * abs(Float64 oracle)', max_abs_error=max_abs_error,
                   counts=counts, scientific_scope='formula and full-raster QA parity; no soil salinity/EC field validation')
    EVIDENCE.write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(json.dumps(summary, indent=2))
    if counts['mask_disagreements'] or counts['numeric_disagreements']:
        raise AssertionError('Full-raster oracle mismatch')


if __name__ == '__main__':
    main()
