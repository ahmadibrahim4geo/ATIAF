# Parameters and retained outputs

Sensor/product is first; output folder is LAST. Input Data Folder accepts one scene or a directory containing scenes. Optional manual mapping follows input and reveals native local file/calibration fields; JSON import is optional. QA, optional mosaic, thematic calculation groups, tool-specific advanced options, optional AOI, native projected metre CRS and opt-in map loading follow. Both hosts expose named initially unchecked calculations without search. QGIS uses native group boxes/conditional settings; Pro uses native parameter categories/enabled controls.

Calibration is applied once. QA_PIXEL/SCL and available saturation flags mask invalid pixels. Bands align to the first required band's grid with nearest-neighbour resampling; selected projected metre CRS is applied to the saved raster. This conservative rule is recorded and is not cross-sensor harmonization. Unknown source CRS or unavailable transformations stop; no grid downloads.

## Quality mask policy (PLAN-0021 audit)

`Full_Strict` is the default for new ArcGIS Pro, QGIS and shared-workflow runs. For Landsat Collection 2 it excludes Fill, dilated cloud, cirrus, cloud, cloud shadow and snow flags; water alone remains eligible. `Cloud_Only_Arid` remains an explicit **exploratory** choice: it can retain flagged cirrus, cloud shadow and dilated cloud pixels, so more coverage does not prove clearer data. `Water_Protected` relaxes only shadow and dilation where the water flag is set; it never revives Fill, Snow or Cloud. `None` disables optional cloud exclusions but still rejects Fill, saturation and Sentinel-2 SCL NoData/saturated classes when those assets are present. Turning off Apply QA has the same structural exclusions when QA files exist. A missing QA file does not establish that a pixel is clear. Saturation is presently checked conservatively across the available QA_RADSAT record, not yet scoped to only selected bands. Older saved processing models with an explicit QA choice retain that choice; review them before rerunning.

The Landsat QA bit definitions and the separate QA_RADSAT record are specified by [USGS](https://www.usgs.gov/landsat-missions/landsat-collection-2-quality-assessment-bands). Sentinel-2 SCL classes need product-specific interpretation; the current policy is not field validation of clouds, shadows or geology. Reports from prior arid-default runs are not retroactively relabeled.

Spectral-index run manifests record the actual QA mode, available QA schemas and method revision. Their fingerprints include the mode, source QA/metadata files, product level, radiometric unit, engine version and selected output CRS. Reruns still recompute; this fingerprint is provenance, not a validated cache shortcut.

`NDSI_SALINITY` is currently unavailable for new processing. The legacy implementation is `(SWIR1 - NIR)/(SWIR1 + NIR)`, the negative of NDMI on the same inputs, while report 0032 describes `(Red - NIR)/(Red + NIR)`. Published uses of the name also differ. No earlier raster is rewritten; the scientific method identity must be resolved and versioned before the option returns. See PLAN-0021 ATF-05 and [FAO's technical manual](https://www.fao.org/fileadmin/user_upload/GSP/pillar4/GSSmap_Technical_manual_3.pdf).

The separately versioned `NDSI_SALINITY_FAO_V1` implements the FAO manual's Red/NIR example on Landsat 8/9 Collection 2 Level-2 surface reflectance only. On the same calibrated pixels this is exactly `-NDVI`; it adds no independent spectral information. Negative operands and zero sums are invalid. A full-raster Landsat 9 numerical and QA readback passed, but no field salinity or electrical-conductivity calibration was performed. Treat it as a candidate covariate requiring local field validation, never a salinity map by itself.

The thermal helper's saved base NDVI now calls the same shared NDVI formula as Tool 01 on calibrated Red/NIR, including undefined zero denominators. The thermal emissivity model separately excludes negative NDVI; the saved base NDVI retains them. Very small nonzero denominators can be numerically unstable and still need product-specific uncertainty review.

Default/equal input destination uses each scene's `Work/Preprocessing_Cache/` and `Results/`. A custom destination creates `<destination>/<scene-folder>/Work` and `Results`. Tools share containers and use immutable run-suffixed filenames. Reruns currently recompute rather than claim an unverified cache hit. Needed intermediate LST may remain. No Results_2. Reports accumulate in `Results/Reports/Runs/` and `Results/Reports/index.html`.

Mosaic requires compatible same-day scenes, retaining individual results/source raster. Temporal currently requires one scene per epoch with matching sensor/level and ordered dates; T2 minus T1. Full/clip are distinct files. Invalid AOI is an error.

Continuous windowed writes use private temporary files. Legacy derived array writers and cumulative index updates need stronger interruption/concurrency validation; complete transactional recovery is not claimed. Map rendering acceptance is separate from saved raster readback.

Spectral results use Results/Spectral_Indices/<category>/<method>/; full and clip products are stored in the same method directory.

## Short filenames and study area

All seven tools expose optional Study Area Name, independently of the AOI polygon. Image names use `[study_]method_YYYYMMDD.tif` from acquisition metadata; temporal differences retain both dates. Processing level/TOA and full source IDs stay in method directories and metadata instead of the filename. Unknown acquisition dates are explicitly `UNDATED`. Windows-invalid characters are sanitized and the study label is bounded to 48 characters. Conflicts add short `_v02` versions; clips add `_CLIP`. RGB companion metadata shares the chosen version. A competing writer is rejected instead of overwriting another result. Cumulative report-index transaction/recovery and a clean-machine journey remain separate checks.

Geological Color Composites uses a ready composition selector (AUTO default), instead of calculation checkboxes, manual channels or display/preview controls. Basic output is analytical RGB plus metadata/reports only. Existing enhanced files are retained.
