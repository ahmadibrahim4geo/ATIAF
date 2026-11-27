"""Read-only real-scene QA coverage comparison for PLAN-0021.

This counts flags, not independently labeled true/false cloud detections.
The oracle expressions are separate from ATIAF's mask implementation.
"""

import json
from pathlib import Path

import numpy as np
import rasterio

from atiaf_core.raster.masks import QualityMaskEngine as Q


ROOT = Path(__file__).resolve().parents[4]
DATA = ROOT / 'Testing Data'
OUT = Path(__file__).with_name('real_qa_comparison.json')


def count_scene(path, schema, saturation=None):
    counts = dict(total=0, fill=0, dilated=0, cirrus=0, cloud=0,
                  shadow=0, snow=0, water=0, saturated=0,
                  strict_valid=0, arid_valid=0, arid_only=0,
                  oracle_disagreements=0)
    with rasterio.open(path) as qa_ds:
        with rasterio.open(saturation) if saturation else _null() as sat_ds:
            for _, window in qa_ds.block_windows(1):
                q = qa_ds.read(1, window=window).astype(np.uint16)
                sat = sat_ds.read(1, window=window).astype(np.uint16) if sat_ds else np.zeros_like(q)
                if schema == 'QA_PIXEL':
                    flags = {key: (q & (1 << bit)) != 0 for key, bit in
                             [('fill', 0), ('dilated', 1), ('cirrus', 2),
                              ('cloud', 3), ('shadow', 4), ('snow', 5), ('water', 7)]}
                    strict_oracle = ~((q & 0b111111) != 0) & (sat == 0)
                    arid_oracle = ~((q & ((1 << 0) | (1 << 3) | (1 << 5))) != 0) & (sat == 0)
                else:
                    flags = {'fill': (q & 7) != 0}
                    strict_oracle = ((q & 7) == 0)
                    arid_oracle = strict_oracle.copy()
                    for shift in (10, 12, 14):
                        strict_oracle &= ((q >> shift) & 3) < 2
                    for shift in (10, 14):
                        arid_oracle &= ((q >> shift) & 3) < 2
                strict = Q.clear_for_schema(q, schema, 'Full_Strict') & (sat == 0)
                arid = Q.clear_for_schema(q, schema, 'Cloud_Only_Arid') & (sat == 0)
                counts['total'] += q.size
                for name, mask in flags.items():
                    counts[name] += int(np.count_nonzero(mask))
                counts['saturated'] += int(np.count_nonzero(sat))
                counts['strict_valid'] += int(np.count_nonzero(strict))
                counts['arid_valid'] += int(np.count_nonzero(arid))
                counts['arid_only'] += int(np.count_nonzero(arid & ~strict))
                counts['oracle_disagreements'] += int(np.count_nonzero(strict != strict_oracle))
                counts['oracle_disagreements'] += int(np.count_nonzero(arid != arid_oracle))
    counts['schema'] = schema
    counts['scene_id'] = path.parent.name
    counts['overlapping_flag_counts_warning'] = 'Individual flag counts overlap and must not be added.'
    return counts


class _null:
    def __enter__(self):
        return None

    def __exit__(self, *_):
        return False


if __name__ == '__main__':
    if OUT.exists():
        raise FileExistsError(OUT)
    legacy = next((DATA / 'LC81760392014234LGN00').glob('*_BQA.TIF'))
    modern_dir = DATA / 'LC09_L2SP_174043_20261105_20261110_02_T1'
    modern = next(modern_dir.glob('*_QA_PIXEL.TIF'))
    sat = next(modern_dir.glob('*_QA_RADSAT.TIF'))
    rows = [count_scene(legacy, 'BQA_PRECOLLECTION'), count_scene(modern, 'QA_PIXEL', sat)]
    if any(row['oracle_disagreements'] for row in rows):
        raise AssertionError('QA engine and independent bit oracle disagree')
    OUT.write_text(json.dumps({'scope': 'coverage and mask parity only; no labeled cloud truth', 'scenes': rows}, indent=2), encoding='utf-8')
    print(json.dumps(rows, indent=2))
