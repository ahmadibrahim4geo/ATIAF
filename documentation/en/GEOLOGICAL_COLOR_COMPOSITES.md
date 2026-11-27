# Geological Color Composites

Choose a ready **Geological composition** for your sensor. AUTO selects Landsat 8/9 **7-5-3** when its calibrated bands are available. The tool assigns the three calculated channels to red, green and blue in that order. These are continuous spectral images, not a rock classification or proof of mineral deposits.

| Landsat 8/9 recipe | Red; green; blue |
|---|---|
| 7-5-3 | B7; B5; B3 |
| CRC1 | B6/B7; B6/B2; (B4/B5)*(B6/B5) |
| CRC2 | B4/B6; B4/B2; B6/B7 |

These three recipes were checked against Figures 3, 10 and 11 of the [Duwi study](https://www.nature.com/articles/s41598-024-66199-3). That verifies formula transcription, not local lithology or the study's atmospheric processing. Other catalog recipes explicitly marked experimental do not inherit that validation. Sentinel-1 radar cannot use these optical recipes. Landsat and Sentinel are different missions.

1. Open the English or Arabic Geological Color Composites tool. Reopen old dialogs after updating the toolbox/plugin.
2. Choose AUTO and the unpacked scene folder, or a parent containing compatible scenes.
3. Keep the available quality masks on; choose one matching composition. No calculation checkbox is needed for this tool. A missing calculation in Geological Analysis is a separate warning requiring a calculation selection.
4. Optionally enter Study Area Name, polygon AOI, native projected metre CRS and Add Results to Map. Output folder is last; blank uses the input location. Custom destinations create a scene-named child.

The basic tool has no stretch, gamma, saturation, custom channels, preset-file, enhanced-display or temporary-preview controls. It saves one analytical Float32 three-band GeoTIFF per selected scene/recipe, metadata and EN/AR reports. No automatic Byte display copy or before/after preview is generated. The GIS host can render the saved bands; its display does not change analytical pixel values. Earlier enhanced products are preserved.

Example: `Results/Geological_Color_Composites/Direct_RGB/L89_753/Analytical/Fayoum_753_20140822.tif`. Ratio products use `Band_Ratio_RGB/L89_CRC1`. Companion Metadata and QA_Reports use the same short versioned stem. Full scene/satellite IDs, exact source bands/wavelengths, calibration keys, QA mode, equations, grid and engine version remain in metadata/reports. A conflict creates `_v02`; old rasters and even orphan metadata are preserved. No UUID or full scene ID is added to the image name.

Necessary physical calibration and QA still run automatically. Landsat C2 L2 optical reflectance uses its documented scale/offset once. The supplied pre-Collection L8 L1T uses MTL TOA calibration `(DN*MULT+ADD)/sin(SUN_ELEVATION)`; **TOA is not surface reflectance** and no atmospheric correction is invented. Correctly calibrated negative values are retained. Ratios mask zero/near-zero denominators and nonfinite values. All three channels share validity; the coarsest selected band defines the grid. AOI clips polygon geometry independently of mosaic. Mosaic requires compatible same-day products and preserves complete RGB triplets and scene provenance.

Legacy BQA has no cloud-shadow or per-band saturation flags. Strict excludes medium/high snow, cirrus and cloud confidence. Arid mode may relax cirrus, but still excludes medium/high cloud and snow. QA opt-out is explicit and does not establish geological accuracy. Fewer masked pixels alone cannot prove recovered rock pixels.

Actual r3 numerical evidence covers the supplied 2014 L8 L1T and 2026 L9 C2 L2 scenes. Sentinel-2 recipes remain experimental with fixture evidence only. The automatic ASTER exact-band/calibration reader remains incomplete; the simple UI does not expose the old expert-stack path. Historical ASTER SWIR additionally requires an acquisition before April 2008. Other Landsat generations need their own compatible recipe/validation; no blanket transfer. See [support/evidence](../../Reports/INDEX.md) and [USGS Level-1 calibration](https://www.usgs.gov/landsat-missions/using-usgs-landsat-level-1-data-product).
