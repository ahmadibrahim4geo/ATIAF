"""Explicit RTE inversion using local radiance/atmosphere and user-parameterized NDVI emissivity.

Reference: Sobrino et al. 2004, doi:10.1016/j.rse.2004.02.003 (RTE/NDVI approach).
The linear soil/vegetation emissivity mixture here has no fixed universal coefficients,
water classifier or automatic atmospheric download. Real-product accuracy is not implied.
"""
import math
from pathlib import Path
import numpy as np

NUMBERS = ('planck_k1', 'planck_k2', 'transmittance', 'upwelling', 'downwelling',
           'ndvi_soil', 'ndvi_vegetation', 'emissivity_soil', 'emissivity_vegetation')

def resolved_options(options, scene=None):
    options=dict(options or {})
    if options.get('vegetation_index','NDVI')!='NDVI':
        raise ValueError('NDVI retrieval: no validated thermal model for the selected vegetation index')
    if scene is not None:
        from atiaf_core.discovery.models import BandRole
        constants=scene.metadata.calibration_fields.get('THERMAL',{})
        for name,key in (('planck_k1','K1'),('planck_k2','K2')):
            if options.get(name) in (None,'') and constants.get(key) is not None:
                options[name]=constants[key]
        if not options.get('radiance_file'):
            thermal=scene.get_band(BandRole.THERMAL_1)
            if thermal and thermal.unit=='radiance': options['radiance_file']=str(thermal.file_path)
    return options


def validate(options, scene=None):
    options=resolved_options(options,scene)
    for name in NUMBERS:
        value = options.get(name)
        if value in (None, '') or not math.isfinite(float(value)):
            raise ValueError('NDVI retrieval requires explicit finite input: ' + name)
    p = {k: float(options[k]) for k in NUMBERS}
    if p['planck_k1'] <= 0 or p['planck_k2'] <= 0 or not 0 < p['transmittance'] <= 1:
        raise ValueError('NDVI retrieval requires positive Planck constants and 0 < transmittance <= 1')
    if min(p['upwelling'], p['downwelling']) < 0 or not 0 <= p['ndvi_soil'] < p['ndvi_vegetation'] <= 1:
        raise ValueError('NDVI retrieval requires nonnegative radiance and ordered NDVI thresholds within [0,1]')
    if any(not 0 < p[k] <= 1 for k in ('emissivity_soil', 'emissivity_vegetation')):
        raise ValueError('NDVI retrieval emissivities must be in (0,1]')
    if not str(options.get('retrieval_provenance') or '').strip():
        raise ValueError('NDVI retrieval requires thermal/atmospheric/emissivity provenance')
    if not options.get('radiance_file') or not Path(options['radiance_file']).is_file():
        raise ValueError('NDVI retrieval requires a local calibrated thermal radiance raster, not official L2 ST or brightness temperature')
    if scene is not None:
        from atiaf_core.discovery.models import BandRole
        if scene.metadata.sensor_family.value != 'Landsat':
            raise ValueError('NDVI retrieval currently accepts Landsat thermal provenance only; optical-only sensors are not thermal')
        if options.get('ndvi_file'):
            if not Path(options['ndvi_file']).is_file():
                raise ValueError('Existing NDVI file does not exist')
        elif not all(scene.has_role(r) and scene.bands[r].unit == 'reflectance' for r in (BandRole.RED, BandRole.NIR)):
            raise ValueError('NDVI retrieval requires existing compatible NDVI or calibrated Red/NIR')
        import rasterio
        reference = next(iter(scene.bands.values())).file_path
        with rasterio.open(reference) as ref:
            for key in ('radiance_file', 'ndvi_file'):
                if not options.get(key):
                    continue
                with rasterio.open(options[key]) as ds:
                    if ds.count != 1 or not ds.crs or ds.crs != ref.crs or ds.transform != ref.transform or ds.shape != ref.shape:
                        raise ValueError('NDVI retrieval inputs must have the same known source CRS/grid/extent; align them explicitly first')
                    if key == 'radiance_file' and any(Path(options[key]).resolve() == a.file_path.resolve() and a.unit == 'Kelvin' for a in scene.bands.values()):
                        raise ValueError('Official L2 ST cannot be re-used as at-sensor radiance')
    return p

def retrieve(ndvi, radiance, parameters):
    p = parameters
    # Negative NDVI is deliberately excluded: it does not provide a universal water emissivity.
    valid = np.isfinite(ndvi) & np.isfinite(radiance) & (ndvi >= 0) & (ndvi <= 1) & (radiance > 0)
    pv = np.clip((ndvi - p['ndvi_soil']) / (p['ndvi_vegetation'] - p['ndvi_soil']), 0, 1) ** 2
    emissivity = p['emissivity_soil'] * (1 - pv) + p['emissivity_vegetation'] * pv
    surface = (radiance - p['upwelling'] - p['transmittance'] * (1-emissivity) * p['downwelling']) / (p['transmittance'] * emissivity)
    with np.errstate(divide='ignore', invalid='ignore'):
        kelvin = p['planck_k2'] / np.log1p(p['planck_k1'] / surface)
    return np.where(valid & (surface > 0) & np.isfinite(kelvin), kelvin, np.nan).astype('float32')

def calculate_ndvi(blocks, scene):
    from atiaf_core.discovery.models import BandRole
    values={}
    for key,role in [('red',BandRole.RED),('nir',BandRole.NIR)]:
        asset=scene.bands[role];raw=blocks[key]
        valid=np.isfinite(raw)
        if asset.nodata is not None: valid &= raw!=asset.nodata
        if asset.valid_min is not None: valid &= raw>=asset.valid_min
        if asset.valid_max is not None: valid &= raw<=asset.valid_max
        values[key]=np.where(valid,raw.astype('float32')*asset.scale_factor+asset.offset,np.nan)
    from atiaf_core.indices.registry import calc_ndvi
    result=calc_ndvi({BandRole.RED:values['red'],BandRole.NIR:values['nir']})
    # Base NDVI is shared with Tool 01. The emissivity model's negative-NDVI
    # exclusion is applied later by retrieve(), not hidden in this product.
    valid=np.isfinite(result)&(result>=-1)&(result<=1)
    return np.where(valid,result,np.nan).astype('float32')


def run(scene, options, output_unit='Celsius', custom_destination=None, aoi_geometry=None, aoi_crs=None, **unused):
    from atiaf_core.discovery.models import BandRole
    from atiaf_core.raster.workspace import WorkspaceManager
    from atiaf_core.raster.windowed import WindowedRasterEngine
    from atiaf_core.raster.clip import PolygonClipEngine
    options=resolved_options(options,scene)
    p=validate(options,scene)
    _,_,_,results,reports=WorkspaceManager.resolve_workspace_roots(scene.scene_path,custom_destination)
    executed=[]
    paths={'radiance':Path(options['radiance_file'])}
    if options.get('ndvi_file'):
        paths['ndvi']=Path(options['ndvi_file'])
    else:
        for key,role in [('red',BandRole.RED),('nir',BandRole.NIR)]: paths[key]=scene.bands[role].file_path
        label='NDVI_TOA' if scene.metadata.radiometric_unit=='toa_reflectance' else 'NDVI'
        ndvi_path=WorkspaceManager.get_output_raster_path(results,'Spectral_Indices/Vegetation',label,scene.metadata.scene_id)
        ndvi_quality=WindowedRasterEngine.process_bands({k:paths[k] for k in ('red','nir')},ndvi_path,lambda b:calculate_ndvi(b,scene))
        executed.append(dict(product_name=label,category='Vegetation',method=label,unit='dimensionless',full_path=str(ndvi_path),
            input_radiometric_unit=scene.metadata.radiometric_unit,statistics=ndvi_quality['statistics'],valid_pixels=ndvi_quality['valid_pixels'],nodata_pixels=ndvi_quality['nodata_pixels']))
        # The persisted NDVI is the actual thermal-model input, not an unrecorded recomputation.
        paths={'radiance':paths['radiance'],'ndvi':ndvi_path}
    thermal=scene.get_band(BandRole.THERMAL_1)
    def compute(blocks):
        raw=blocks['radiance'].astype('float32')
        if thermal and Path(options['radiance_file']).resolve()==thermal.file_path.resolve():
            valid=np.isfinite(raw)
            if thermal.valid_min is not None: valid &= raw>=thermal.valid_min
            if thermal.valid_max is not None: valid &= raw<=thermal.valid_max
            radiance=np.where(valid,raw*thermal.scale_factor+thermal.offset,np.nan)
        elif options.get('apply_radiance_scale'):
            radiance=raw*options.get('radiance_scale',1.)+options.get('radiance_offset',0.)
        else: radiance=raw
        kelvin=retrieve(blocks['ndvi'],radiance,p)
        return kelvin-273.15 if output_unit=='Celsius' else kelvin
    name='LST_NDVI_RTE_'+output_unit.upper()
    path=WorkspaceManager.get_output_raster_path(results,'Surface_Temperature',name,scene.metadata.scene_id)
    quality=WindowedRasterEngine.process_bands(paths,path,compute)
    clipped=None
    if aoi_geometry is not None:
        clipped=WorkspaceManager.get_output_raster_path(results,'Surface_Temperature',name,scene.metadata.scene_id,is_clip=True,aoi_slug='CLIP')
        PolygonClipEngine.clip_raster_file(path,clipped,aoi_geometry,aoi_crs=aoi_crs)
    record=dict(product_name=name,category='Surface_Temperature',method='NDVI_RTE_USER_MIXTURE',unit=output_unit,
        full_path=str(path),clipped_path=str(clipped) if clipped else None,ndvi_input=str(paths['ndvi']),
        statistics=quality['statistics'],valid_pixels=quality['valid_pixels'],nodata_pixels=quality['nodata_pixels'])
    executed.insert(0,record)
    run_dir=WorkspaceManager.create_run_manifest(reports,scene.metadata.scene_id,'02_Surface_Temperature',
        dict(options,output_unit=output_unit,equation='Lsurface=(Lsensor-Lup-tau*(1-epsilon)*Ldown)/(tau*epsilon); T=K2/ln(1+K1/Lsurface)',
            method_scope='Explicit local atmosphere and linear soil/vegetation emissivity mixture; negative NDVI masked; not official ST or field accuracy',
            ndvi_input=str(paths['ndvi']),planck_source='Actual metadata or explicit local override; no platform constants guessed'),
        executed,{'executed_count':len(executed)},['NDVI saved and reused; no assumed atmosphere; no downloads; scalar inputs require local justification'])
    return dict(run_dir=str(run_dir),executed_products=executed)
