"""Independent reviewer: real raster/calibration/math, not core formulas as oracle."""
import csv,hashlib,json,math,re,sys,time,uuid
from pathlib import Path
from contextlib import ExitStack
import numpy as np
import rasterio
ROOT=Path(__file__).resolve().parents[5]
while not (ROOT/'AGENTS.md').is_file():ROOT=ROOT.parent
sys.path.insert(0,str(ROOT))
from atiaf_core.workflow import run_tool
from atiaf_core.basic_composites import basic_request

STAMP='review_'+time.strftime('%Y%m%d_%H%M%S')+'_'+uuid.uuid4().hex[:6]
EVIDENCE=Path(__file__).parent/STAMP
RESULTS=ROOT/'Testing Results'/'PLAN-0019_r3'/'reviewer'/STAMP


def metadata(scene):
    path=next(scene.glob('*_MTL.txt'));stack=[];m={};origins={}
    for line in path.read_text('utf-8').splitlines():
        if '=' not in line:continue
        key,value=[x.strip() for x in line.split('=',1)];value=value.strip('"')
        if key=='GROUP':stack.append(value);continue
        if key=='END_GROUP':stack.pop();continue
        if any(s.startswith('LEVEL1_') for s in stack):continue
        if key not in m:m[key]=value;origins[key]='/'.join(stack)
    modern=m.get('COLLECTION_NUMBER')=='02' and m.get('PROCESSING_LEVEL')=='L2SP'
    if not modern:assert m['SPACECRAFT_ID']=='LANDSAT_8' and m['DATA_TYPE']=='L1T' and 'COLLECTION_NUMBER' not in m
    bands={n:scene/m[f'FILE_NAME_BAND_{n}'] for n in (2,3,4,5,6,7)}
    return dict(path=path,m=m,origins=origins,modern=modern,bands=bands)


def scale(raw,n,meta):
    if meta['modern']:return raw.astype('float64')*.0000275-.2
    m=meta['m'];return (raw.astype('float64')*float(m[f'REFLECTANCE_MULT_BAND_{n}'])+float(m[f'REFLECTANCE_ADD_BAND_{n}']))/math.sin(math.radians(float(m['SUN_ELEVATION'])))


def expected(raw,kind,meta):
    b={n:scale(a,n,meta) for n,a in raw.items()}
    with np.errstate(divide='ignore',invalid='ignore',over='ignore'):
        if kind=='DIRECT':v=np.stack([b[7],b[5],b[3]])
        elif kind=='CRC1':v=np.stack([b[6]/b[7],b[6]/b[2],(b[4]/b[5])*(b[6]/b[5])])
        elif kind=='NDVI':v=((b[5]-b[4])/(b[5]+b[4]))[None,...]
        elif kind=='IRON':v=(b[4]/b[2])[None,...]
        elif kind=='ST':v=(raw[10].astype('float64')*.00341802+149-273.15)[None,...]
        else:raise ValueError(kind)
    return v


def qa_clear(q,meta,sat=None):
    if meta['modern']:
        good=(q&63)==0 # Full_Strict: fill,dilation,cirrus,cloud,shadow,snow
        if sat is not None:good &= sat==0
    else:
        good=(q&7)==0
        for shift in (10,12,14):good &= ((q>>shift)&3)<2
    return good


def inspect_output(path,kind,meta):
    required={'DIRECT':[7,5,3],'CRC1':[2,4,5,6,7],'NDVI':[4,5],'IRON':[4,2],'ST':[10]}[kind]
    bandpaths=dict(meta['bands'])
    if kind=='ST':bandpaths[10]=path_scene=meta['path'].parent/meta['m']['FILE_NAME_BAND_ST_B10']
    row={};maxerr=np.zeros(3 if kind in ('DIRECT','CRC1') else 1)
    with ExitStack() as handles:
        out=handles.enter_context(rasterio.open(path))
        source={n:handles.enter_context(rasterio.open(bandpaths[n])) for n in required}
        qa_path=next(meta['path'].parent.glob('*_QA_PIXEL.TIF')) if meta['modern'] else next(meta['path'].parent.glob('*_BQA.TIF'))
        qa=handles.enter_context(rasterio.open(qa_path))
        sat=handles.enter_context(rasterio.open(next(meta['path'].parent.glob('*_QA_RADSAT.TIF')))) if meta['modern'] else None
        for ds in [*source.values(),qa]+([sat] if sat else []):
            assert (ds.crs,ds.transform,ds.width,ds.height)==(out.crs,out.transform,out.width,out.height),'Grid mismatch'
        assert out.dtypes==('float32',)*out.count
        assert out.count==(3 if kind in ('DIRECT','CRC1') else 1)
        valid=0;no_data=0;nonfinite=0;mask_disagree=0
        sums=np.zeros(out.count);squares=np.zeros(out.count);lo=np.full(out.count,np.inf);hi=np.full(out.count,-np.inf)
        # Full raster moments and common RGB mask; full source-mask oracle for RGB.
        for _,win in out.block_windows(1):
            v=out.read(window=win);masks=out.read_masks(window=win)>0
            assert np.all(masks==masks[0]),'RGB channel validity mismatch'
            good=masks[0];finite=np.all(np.isfinite(v),axis=0)
            nonfinite+=int(np.count_nonzero(good&~finite));good &= finite
            values=v[:,good].astype('float64');valid+=values.shape[1];no_data+=int(good.size-values.shape[1])
            if values.size:
                sums+=values.sum(axis=1);squares+=(values*values).sum(axis=1)
                lo=np.minimum(lo,values.min(axis=1));hi=np.maximum(hi,values.max(axis=1))
            if out.count==3:
                raw={n:ds.read(1,window=win) for n,ds in source.items()}
                q=qa.read(1,window=win);s=sat.read(1,window=win) if sat else None
                oracle=qa_clear(q,meta,s)
                for n,a in raw.items():oracle &= (a>=1)&(a<=65455 if meta['modern'] else a<65535)
                exp=expected(raw,kind,meta)
                oracle &= np.all(np.isfinite(exp),axis=0)
                if kind=='CRC1':
                    oracle &= np.minimum.reduce([abs(scale(raw[n],n,meta)) for n in (2,5,7)])>1e-8
                mask_disagree+=int(np.count_nonzero(good!=oracle))
        assert valid>100 and nonfinite==0
        rng=np.random.default_rng(20261122)
        pix=np.stack([rng.integers(0,out.height,4000),rng.integers(0,out.width,4000)],axis=1)
        coords=[out.xy(int(y),int(x)) for y,x in pix]
        obs=np.asarray(list(out.sample(coords))).T.astype('float64')
        good=np.all(np.isfinite(obs),axis=0)
        if out.nodata is not None and not np.isnan(out.nodata):good &= np.all(obs!=out.nodata,axis=0)
        raw={n:np.asarray(list(ds.sample(coords)))[:,0] for n,ds in source.items()}
        q=np.asarray(list(qa.sample(coords)))[:,0];s=np.asarray(list(sat.sample(coords)))[:,0] if sat else None
        good &= qa_clear(q,meta,s)
        for n,a in raw.items():good &= (a>=1)&(a<=65455 if meta['modern'] else a<65535)
        exp=expected(raw,kind,meta);good &= np.all(np.isfinite(exp),axis=0)
        if kind in ('CRC1','IRON','NDVI'):
            denom=abs(scale(raw[2],2,meta)) if kind=='IRON' else abs(scale(raw[5],5,meta)+scale(raw[4],4,meta)) if kind=='NDVI' else np.minimum.reduce([abs(scale(raw[n],n,meta)) for n in (2,5,7)])
            good &= denom>.005
        if kind=='NDVI':good &= (exp[0]>=-1)&(exp[0]<=1)
        obs,exp=obs[:,good],exp[:,good];pix=pix[good]
        assert obs.shape[1]>=100
        err=abs(obs-exp);maxerr=err.max(axis=1)
        tolerance=1e-5+2e-5*abs(exp)
        assert np.all(err<=tolerance),f'Independent arithmetic mismatch {kind}: {maxerr}'
        with (EVIDENCE/(path.stem+'_'+kind+'_pixels.csv')).open('x',newline='',encoding='utf-8') as f:
            w=csv.writer(f);w.writerow(['row','column','channel','saved','expected_float64','abs_error'])
            chosen=np.linspace(0,len(pix)-1,100,dtype=int)
            for i in chosen:
                for channel in range(out.count):w.writerow([*pix[i],channel+1,obs[channel,i],exp[channel,i],err[channel,i]])
        means=sums/valid;std=np.sqrt(np.maximum(0,squares/valid-means*means))
        row=dict(path=str(path),kind=kind,status='pass',grid=dict(crs=out.crs.to_string(),width=out.width,height=out.height,transform=list(out.transform),resolution=list(out.res)),
            channels=out.count,description=out.descriptions,nodata='NaN' if out.nodata is not None and np.isnan(out.nodata) else out.nodata,
            full_statistics=dict(valid_per_channel=valid,nodata_per_channel=no_data,unmasked_nonfinite=nonfinite,min=lo.tolist(),max=hi.tolist(),mean=means.tolist(),std_population=std.tolist()),
            full_rgb_source_mask_disagreement_pixels=mask_disagree if out.count==3 else 'not_full_tested',
            stable_native_samples=obs.shape[1],max_abs_error=maxerr.tolist(),tolerance='1e-5+2e-5*abs(Float64 reference)',
            sampled_quantiles=dict(percentiles=[0,1,2,25,50,75,98,99,100],channels=np.percentile(obs,[0,1,2,25,50,75,98,99,100],axis=1).T.tolist()),
            source_policy='C2L2 DN*.0000275-.2; ST DN*.00341802+149-273.15' if meta['modern'] else 'Exact per-band L1T MTL REFLECTANCE_MULT/ADD divided by sin(SUN_ELEVATION)')
        assert mask_disagree==0,f'RGB full-mask mismatch: {mask_disagree}'
    return row


def main():
    EVIDENCE.mkdir(parents=True,exist_ok=False);RESULTS.mkdir(parents=True,exist_ok=False)
    scenes=[ROOT/'Testing Data'/name for name in ('LC81760392014234LGN00','LC09_L2SP_174043_20261105_20261110_02_T1')]
    before={str(p):dict(size=p.stat().st_size,mtime_ns=p.stat().st_mtime_ns) for scene in scenes for p in scene.iterdir() if p.is_file()}
    metas={scene.name:metadata(scene) for scene in scenes}
    hashes={str(m['path']):hashlib.sha256(m['path'].read_bytes()).hexdigest() for m in metas.values()}
    results=[];failures=[];jobs=[]
    legacy=metas[scenes[0].name]
    with rasterio.open(next(scenes[0].glob('*_BQA.TIF'))) as qa:
        counts=dict(total=qa.width*qa.height,nonfill=0,cloud_medium_or_high=0,cloud_high=0)
        for _,win in qa.block_windows(1):
            q=qa.read(1,window=win);clear=(q&7)==0
            counts['nonfill']+=int(clear.sum());counts['cloud_medium_or_high']+=int(np.count_nonzero(clear&(((q>>14)&3)>=2)));counts['cloud_high']+=int(np.count_nonzero(clear&(((q>>14)&3)==3)))
    (EVIDENCE/'legacy_cloud_counts.json').write_text(json.dumps(counts,indent=2),'utf-8');print('Legacy QA:',counts,flush=True)
    for scene in scenes:
        meta=metas[scene.name];unit='modern' if meta['modern'] else 'legacy'
        for code,kind in [('AUTO','DIRECT'),('L89_CRC1','CRC1')]:
            selected,opts=basic_request({'geological_preset':code,'study_area_name':'Review'+unit.title(),'qa_mask_mode':'Full_Strict'})
            jobs.append((scene,'geological_composites',selected,opts,kind))
        jobs.append((scene,'spectral_indices',['NDVI'],dict(study_area_name='Review'+unit.title(),qa_mask_mode='Full_Strict',allow_toa=not meta['modern']),'NDVI'))
        jobs.append((scene,'geological_analysis',['IRON_OXIDE'],dict(study_area_name='Review'+unit.title(),qa_mask_mode='Full_Strict',allow_toa=not meta['modern']),'IRON'))
        if meta['modern']:jobs.append((scene,'surface_temperature',['LST_CELSIUS'],dict(study_area_name='ReviewModern',qa_mask_mode='Full_Strict'),'ST'))
    for scene,tool,selected,opts,kind in jobs:
        label=('modern' if metas[scene.name]['modern'] else 'legacy')+'_'+kind
        print('RUN',label,flush=True);started=time.monotonic()
        try:
            dest=RESULTS/label
            run=run_tool(tool,scene,selected,options=opts,output_folder=dest,language='en',progress=lambda m:None)
            assert len(run['OUTPUT_RASTERS'])==1
            if kind in ('DIRECT','CRC1'):
                assert not run['DISPLAY_RASTERS'] and not run['PREVIEWS']
                assert not list(dest.rglob('*.preview.html')) and not list(dest.rglob('*_DISPLAY.tif'))
                meta_file=next(dest.rglob('Metadata/*.json'));saved_meta=json.loads(meta_file.read_text('utf-8'))
                assert saved_meta['display']['enhancement']=='none' and saved_meta['sources'] and saved_meta['actual_satellite']
            out=Path(run['OUTPUT_RASTERS'][0]);assert len(out.stem)<=65 and '_RUN-' not in out.name and '_FULL' not in out.name
            assert metas[scene.name]['m']['DATE_ACQUIRED'].replace('-','') in out.name
            row=inspect_output(out,kind,metas[scene.name]);row.update(scene=scene.name,tool=tool,elapsed_seconds=time.monotonic()-started,result=run)
            results.append(row);print('PASS',label,row['stable_native_samples'],row['max_abs_error'],flush=True)
        except Exception as exc:
            import traceback
            failures.append(dict(label=label,error=repr(exc),traceback=traceback.format_exc()));print(traceback.format_exc(),flush=True)
        (EVIDENCE/'results_progress.json').write_text(json.dumps(dict(results=results,failures=failures),indent=2,allow_nan=False),'utf-8')
    no_atmos_dest=RESULTS/'legacy_no_atmosphere'
    try:
        run_tool('surface_temperature',scenes[0],['LST'],options=dict(ndvi_assisted=True,study_area_name='NoAtmos'),output_folder=no_atmos_dest)
        missing=dict(status='fail',reason='Unexpected LST creation without atmosphere')
    except ValueError as exc:
        missing=dict(status='pass',rejection=str(exc),no_rasters=not list(no_atmos_dest.rglob('*.tif')))
        assert missing['no_rasters']
    after={str(p):dict(size=p.stat().st_size,mtime_ns=p.stat().st_mtime_ns) for scene in scenes for p in scene.iterdir() if p.is_file()}
    unchanged=before==after and all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in hashes.items())
    assert unchanged
    payload=dict(status='pass' if not failures and missing['status']=='pass' else 'partial',date=time.strftime('%Y-%m-%d'),
        execution='Independent reviewer, standalone Python; no field/host GUI accuracy claim',results_directory=str(RESULTS),
        evidence_directory=str(EVIDENCE),source_stat_unchanged=unchanged,source_files_before=before,source_files_after=after,metadata_hashes=hashes,
        results=results,failures=failures,legacy_without_atmosphere=missing,legacy_cloud_counts=counts,
        coverage_limits=['No real Sentinel2/ASTER or independent rocky field reference','No licensed-host live GUI interaction here','No atmospheric/field truth validating legacy LST'],
        command='{LOCAL_USER}/AppData/Local/Python/pythoncore-3.14-64/python.exe Reports/evidence/PLAN-0019/r3/reviewer/review_real_data.py')
    (EVIDENCE/'review_results.json').write_text(json.dumps(payload,indent=2,allow_nan=False),'utf-8')
    print('EVIDENCE',EVIDENCE,'STATUS',payload['status'],flush=True)


if __name__=='__main__':main()
