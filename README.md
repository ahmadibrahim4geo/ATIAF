<p align="center"><img src="documentation/assets/atiaf-logo.png" width="380" alt="ATIAF logo"></p>
<p align="center"><img src="documentation/assets/atiaf-banner.png" width="100%" alt="Illustrative ATIAF workflow banner"></p>

# ATIAF

[![License: MIT](https://img.shields.io/badge/License-MIT-075f9c.svg)](LICENSE)
[![Development version](https://img.shields.io/badge/version-1.0.6.dev0-d99b26.svg)](CHANGELOG.md)
[![Headless checks](https://github.com/ahmadibrahim4geo/ATIAF/actions/workflows/structure-check.yml/badge.svg)](https://github.com/ahmadibrahim4geo/ATIAF/actions/workflows/structure-check.yml)

**Advanced Thematic Imagery Analysis Framework** · MIT · Local satellite imagery analysis.

[العربية](README.ar.md) · [Documentation portal](documentation/index.html) · [Quick start](documentation/en/QUICK_START.md) · [Evidence](Reports/INDEX.md)

One engine, **`atiaf_core` with I**, serves separate native ArcGIS Pro and QGIS adapters. Computation uses your locally downloaded/unpacked images, without provider login, API keys or automatic imagery downloads.

**1.0.6.dev0 is a development recovery build.** Earlier v1.0.0 stable-readiness claims are superseded by [report 0015](Reports/0015_recovery_audit.md). Synthetic tests, native host execution, real satellite products and clean installation are separate evidence levels. See [current state](PROJECT_STATE.md).

## Latest fixes and verification

Version **1.0.6.dev0** remains a development build. The owner explicitly authorized direct publication to `main` on 2026-11-27. Publication does not close the scientific audit or establish field accuracy.

- **Geological Color Composites:** one ready recipe selector; AUTO uses Landsat 8/9 7-5-3. Analytical three-band RGB only; contrast/gamma/saturation enhancements and temporary previews are deferred.
- **Output names:** optional study label in all seven tools; short names such as `Fayoum_753_20140822.tif` and `NDVI_20261105.tif`. Full scene/procedure provenance remains in metadata/reports; earlier products are preserved.
- **Surface temperature:** NDVI is computed from bands, saved and actually used by the supported emissivity/RTE model. Atmospheric inputs are required when the method needs them; official Level-2 ST is not corrected twice.
- **Pro and quality fixes:** dependency loading at tool invocation, corrected legacy cloud-confidence masking, and protection for existing rasters/companion metadata.
- **Scientific audit, QA:** `Full_Strict` is now the default in the shared workflow and both host adapters. `Cloud_Only_Arid` remains an explicit exploratory choice. Water protection no longer admits Fill or Snow; disabling optional QA still excludes available Fill, saturation and structural NoData flags. QA choices and source files are included in spectral-index fingerprints.
- **Scientific audit, formulas:** the ambiguous legacy `NDSI_SALINITY` method is gated without rewriting old outputs. The new `NDSI_SALINITY_FAO_V1` Red/NIR proxy is limited to eligible Landsat 8/9 C2 L2 surface-reflectance products; on identical valid pixels it equals `-NDVI`, and does not measure salt concentration. The thermal helper now uses the shared base NDVI calculation.

Latest observed verification: **212 headless tests and 12 native QGIS tests passed**. A full real Landsat 9 readback of the FAO proxy had **zero mask and numerical tolerance disagreements** across 58,992,861 pixels; read-only Landsat 8/9 QA-bit comparisons also agreed with independent expressions. Earlier [report 0035](Reports/0035_usability_real_imagery_review_and_local_delivery.md) recorded 10 native Pro checks, 13 QGIS checks and nine independently reviewed real products; those earlier host counts were **not rerun** for this change. Pro `arcpy` import stalled in the current audit; browser interaction testing also failed to expose its local endpoint. Field accuracy, real Sentinel-2/ASTER support, clean installation and an interactive Pro journey remain unverified.

See [scientific remediation report 0039](Reports/0039_qa_salinity_and_ndvi_scientific_remediation.md), [current project state](PROJECT_STATE.md) and the [active audit plan](Development_Plans/Active/PLAN-0021_ATIAF_Scientific_and_Technical_Audit_Remediation.md). Refresh/reopen tool dialogs after updating the source. Existing ZIP/wheel files are earlier builds, not packages for this source revision.

## At a glance

| Platform | Entry point | Scope |
|---|---|---|
| ArcGIS Pro | Native English/Arabic Python toolboxes | Requires your separately installed, licensed Pro environment |
| QGIS | Installable Processing provider ZIP | Uses your independently installed QGIS and its scientific dependencies |
| Shared Python core | `atiaf_core/` | One source for discovery, science gates, processing and provenance |
| Documentation | [Offline Index](index.html) · [English](documentation/en/QUICK_START.md) · [العربية](documentation/ar/QUICK_START.md) | Bilingual use guides, formulas, output interpretation and evidence |

**Local by design:** choose a sensor/product, supply imagery or explicit manual bands, select calculations, optionally mosaic/clip, choose a native projected metre CRS, then save. Work/Results accumulate without replacing earlier products. Optional map loading happens sequentially.

## First run

1. Keep the repository together. In Pro open [ATIAF.pyt](ArcGIS%20Pro%20Tools/ATIAF.pyt) for English or [ATIAF_AR.pyt](ArcGIS%20Pro%20Tools/ATIAF_AR.pyt) for Arabic. [Installation](documentation/en/INSTALLATION.md).
2. For QGIS build with `python tools/build_qgis_plugin.py`, install `QGIS Tools/Distribution/ATIAF-QGIS-1.0.6.dev0.zip` using the native plugin manager, enable ATIAF and reopen old dialogs. Source stays under QGIS Tools/atiaf; the ZIP bundles core and bilingual HTML help. Tool language follows QGIS.
3. Follow **sensor/product → input → QA → optional mosaic → explicit calculations → optional polygon AOI → native projected metre CRS → optional map loading → output folder LAST**. Calculation boxes start empty except the basic geological recipe selector, whose default is AUTO.
4. For NDVI select Landsat C2 L2 SR with red, NIR and QA assets. Check NDVI, leave mosaic off and AOI empty, reuse a suitable known source CRS, and inspect the raster plus `Results/Reports/index.html`.

### Obtain the QGIS package

After a successful [Headless package verification workflow](https://github.com/ahmadibrahim4geo/ATIAF/actions/workflows/structure-check.yml), download the **ATIAF-QGIS-development** artifact and extract its outer Actions archive to find the installable plugin ZIP. GitHub requires sign-in to download workflow artifacts. These are development builds, not stable releases.

To build locally from the repository root:

```bash
git clone https://github.com/ahmadibrahim4geo/ATIAF.git
cd ATIAF
python tools/build_qgis_plugin.py
```

The builder preserves existing packages. Use `--output` with a new filename for another build. Install the resulting ZIP in QGIS → Plugins → Manage and Install Plugins → Install from ZIP. Keep Pro/QGIS Python stacks separate; see [installation requirements](documentation/en/INSTALLATION.md).

## Seven independent tools

Spectral Indices, Surface Temperature, Thermal & Urban, Environmental & Drought, Geological & Mineral, Temporal Change and [Geological Color Composites](documentation/en/GEOLOGICAL_COLOR_COMPOSITES.md) share metadata discovery, QA, AOI, CRS and output rules. Eligibility depends on actual bands, product level and required inputs; a catalog entry is not universal sensor support.

Geological composites use ready recipes, AUTO default 7-5-3 for Landsat 8/9, and save analytical Float32 RGB without automatic enhanced display or temporary preview. Optional study labels produce short `[study_]method_YYYYMMDD.tif` names in all seven tools. Full provenance stays in metadata/reports; previous products are preserved.

NDVI is the first/default supported thermal vegetation driver: calculated from bands, saved and actually used. Real local atmosphere and justified emissivity inputs are required for Level-1 derivation. Official L2 ST is scaled once. Signed optical calibration is preserved; masks/invalid denominators correctly create NoData. QA modes trade exclusions, not prove recovered geology.

## Validation and evidence

Current evidence is tracked in [numbered reports](Reports/INDEX.md) and [project state](PROJECT_STATE.md). Independent r3 arithmetic/mask tests covered nine outputs from the two supplied L8 L1T/L9 L2 scenes; PLAN-0021 adds bounded QA-bit and FAO-proxy full-raster checks. Native host execution, interactive GUI, field lithology/temperature and clean-machine installation remain distinct checks. No blanket sensor support, no universal geological colors, no zero-NoData or field-accuracy guarantee.

## Development

In a separate compatible developer environment:

```bash
python -m pip install .
python tools/build_documentation.py
python tools/validate_package.py
python -m unittest discover tests
```

Native GIS tests run separately in their vendor runtimes. Never install arbitrary binary packages into Pro/QGIS to make a headless check pass. See [contributing](.github/CONTRIBUTING.md), [security/private data](.github/SECURITY.md) and [citation metadata](CITATION.cff). Cite each scientific method's original research alongside this software.

## Repository guide

| Folder | Purpose |
|---|---|
| `atiaf_core/` | Sole shared processing engine; no second implementation with Y |
| `ArcGIS Pro Tools/`, `QGIS Tools/` | Separate thin host adapters |
| `documentation/` | EN/AR help, offline HTML portal, assets; specifications/decisions/roadmaps in `project/` |
| `scientific_library/` | Scientific candidates, sensors and provenance; separate from runnable support |
| `tools/` | Developer maintenance, validation, environment checks and packaging; not GIS analysis tools |
| `tests/` | Synthetic regressions and native host checks |
| `Development_Plans/`, `Reports/` | Numbered plans and immutable evidence |

All tools append to shared `Work/` and `Results/`, preserve earlier products, and use a scene-named folder under a custom destination. Mosaic requires compatible same-day scenes. [Output details](documentation/en/TOOL_UI_AND_WORKSPACE.md).

Original code is MIT. Supplied logo/banner are used at the owner's request; the banner illustrates a workflow and is not runtime evidence. No bulk Index DataBase or external formula catalog is redistributed. [Licenses](development_resources/THIRD_PARTY_LICENSE_POLICY.md) · [Sources](development_resources/SOURCES.md) · [Agent contract](AGENTS.md).


Historical legacy imagery/output audit (report0029): shared metadata/QA/calibration, diagnostic NDVI_TOA, readable outputs and independent unchanged-CRC1 evidence. See [audit delivery0029](Reports/0029_legacy_imagery_audit_fixes_and_validation.md); current sensor support is limited by its explicit real/fixture matrix. Supplied plans move into numbered plan folders, with pristine references only in Source_Archive.
