"""One-off, local, reviewed documentation synchronization for PLAN-0019 r3."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[4]
version='1.0.6.dev0'
for name in ('pyproject.toml','atiaf_core/__init__.py','QGIS Tools/atiaf/metadata.txt',
             'documentation/en/INSTALLATION.md','documentation/ar/INSTALLATION.md','QGIS Tools/Distribution/README.md'):
    path=ROOT/name
    path.write_text(path.read_text('utf-8').replace('1.0.4.dev0',version),'utf-8')

def write(name,text): (ROOT/name).write_text(text.strip()+'\n','utf-8')
write('documentation/en/GEOLOGICAL_COLOR_COMPOSITES.md','''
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
''')
write('documentation/ar/GEOLOGICAL_COLOR_COMPOSITES.md','''
# التراكيب اللونية الجيولوجية

اختر **التركيب الجيولوجي** الجاهز المناسب للمستشعر. الاختيار التلقائي يستخدم تركيب **7-5-3** للاندسات 8/9 عند توافر الباندات المعايرة. توضع القنوات الثلاث بالترتيب في الأحمر والأخضر والأزرق. الألوان تظهر اختلاف الاستجابة الطيفية؛ ولا تمثل تصنيفًا مؤكدًا للصخور أو إثباتًا لوجود معدن.

| تركيب لاندسات 8/9 | الأحمر؛ الأخضر؛ الأزرق |
|---|---|
| 7-5-3 | B7; B5; B3 |
| CRC1 | B6/B7; B6/B2; (B4/B5)*(B6/B5) |
| CRC2 | B4/B6; B4/B2; B6/B7 |

راجعت معادلات هذه التراكيب وترتيب قنواتها في الأشكال 3 و10 و11 من [دراسة ضوي](https://www.nature.com/articles/s41598-024-66199-3). ذلك يثبت نقل الوصفة، ولا يثبت نوع الصخور محليًا أو تكرار المعالجة الجوية بالدراسة. التركيبات الموسومة بالتجريبية لها حالة منفصلة. سنتينل ولاندسات مهمتان مختلفتان، ورادار سنتينل-1 لا يستخدم هذه التراكيب البصرية.

1. افتح أداة التراكيب اللونية الجيولوجية بالعربية، وأعد فتح نافذة الأداة بعد تحديثها.
2. اختر المستشعر تلقائيًا ومجلد المرئية المفكوكة، أو مجلدًا يحتوي مرئيات متوافقة.
3. أبق أقنعة الجودة المتاحة مفعلة واختر تركيبًا مناسبًا. هذه الأداة لا تحتاج مربع اختيار حساب. تحذير عدم اختيار حساب في أداة التحليل الجيولوجي منفصل ويزول باختيار حساب مناسب.
4. اسم منطقة الدراسة اختياري، وكذلك مضلع القص ونظام إحداثيات مسقط بالمتر وإضافة النتائج للخريطة. مجلد الإخراج آخر إعداد؛ تركه فارغًا يستخدم موقع الإدخال، والموقع المخصص ينشئ مجلدًا باسم المرئية.

الأداة المبسطة لا تعرض تحسين التباين أو جاما أو التشبع أو القنوات المخصصة أو استيراد التركيبات أو المعاينة المؤقتة. تحفظ صورة تحليلية ثلاثية الباندات بدقة Float32 لكل مرئية وتركيب، مع البيانات الوصفية والتقارير العربية والإنجليزية. لا تنشئ تلقائيًا صورة محسنة للعرض أو معاينة قبل وبعد. يستطيع برنامج الخرائط عرض الباندات دون تغيير قيم الملف التحليلي. تبقى المخرجات القديمة محفوظة.

مثال الاسم: `Fayoum_753_20140822.tif` داخل `Results/Geological_Color_Composites/Direct_RGB/L89_753/Analytical`. تستخدم النسب `Band_Ratio_RGB/L89_CRC1`. تتبع ملفات البيانات الوصفية والجودة الاسم القصير نفسه. تحفظ هوية المرئية والمستشعر وملفات الباندات وأطوالها الموجية ومفاتيح المعايرة والمعادلات والشبكة ونمط الجودة بالتقارير. التعارض ينتج `_v02` ويحفظ النتائج السابقة، حتى البيانات الوصفية التي لم تعد صورتها موجودة.

تظل المعايرة الفيزيائية والجودة ضروريتين وتطبقان تلقائيًا. تستخدم منتجات لاندسات الحديثة معاملاتها مرة واحدة. تستخدم مرئية 2014 القديمة انعكاس أعلى الغلاف الجوي من مفاتيح البيانات الوصفية: `(DN*MULT+ADD)/sin(SUN_ELEVATION)`. هذا ليس انعكاس سطح الأرض ولا تصحيحًا جويًا مخمنًا. تحتفظ الأداة بالقيم السالبة المعايرة، وتستبعد المقامات الصفرية والقيم غير المنتهية. تشترك القنوات الثلاث في قناع صلاحية واحد وشبكة أ粗 الباندات المختارة. القص بالمضلع مستقل عن الدمج؛ والدمج يتطلب توافق المستشعر والمستوى واليوم ويحفظ مصدر القنوات الثلاث معًا.

جودة المرئية القديمة لا تحتوي علم ظل السحب أو التشبع لكل باند. يستبعد النمط الصارم ثقة السحب والثلوج والسحب الرقيقة المتوسطة والعالية. قد يتساهل النمط الجاف مع السحب الرقيقة، لكنه يستبعد ثقة السحب والثلوج المتوسطة والعالية. انخفاض عدد البكسلات المحجوبة وحده لا يثبت استعادة صخور صحيحة.

يغطي التحقق العددي الفعلي مرئية لاندسات 8 القديمة لعام 2014 ومرئية لاندسات 9 الحديثة لعام 2026 المتاحتين. تراكيب سنتينل-2 تجريبية واختباراتها صناعية فقط. قارئ باندات ومعايرة أستر التلقائي غير مكتمل، ولا تعرض الواجهة المبسطة مسار التعيين الخبير القديم؛ كما تتطلب باندات أستر تحت الحمراء القصيرة تاريخًا قبل أبريل 2008. لا يعمم هذا الدعم على أجيال لاندسات الأخرى. راجع [التقارير](../../Reports/INDEX.md) و[مرجع معايرة لاندسات](https://www.usgs.gov/landsat-missions/using-usgs-landsat-level-1-data-product).
'''.replace('أ粗 الباندات','أقل الباندات دقة من بين الباندات'))

for lang in ('en','ar'):
    path=ROOT/f'documentation/{lang}/SURFACE_TEMPERATURE.md'
    prefix=('''\n## Automatic vegetation input\n\nNDVI is first/default and currently the only validated vegetation-driver equation implemented in this thermal model. When enabled, the tool computes NDVI from calibrated red/NIR, saves it under `Results/Spectral_Indices/Vegetation/NDVI` (or `NDVI_TOA` for an eligible diagnostic Level-1 input), then reads that saved raster into emissivity/RTE. It is a driver, not added directly to temperature. Other vegetation indices need separately justified thermal models. Advanced controls optionally reuse NDVI/radiance or override metadata Planck constants. Missing K1/K2 are read from the actual thermal metadata when available; no platform constants or transparent atmosphere are guessed. Required local atmospheric terms remain visible only for the NDVI retrieval. Missing justified emissivities/thresholds must also be supplied.\n\nThe supplied legacy L1T cannot produce a defensible corrected LST without these ancillary inputs: this is an explicit rejection, not a folder error. The supplied modern L2 official ST uses its own documented scaling without a second NDVI correction. Synthetic RTE arithmetic and real official-ST readback do not establish field temperature accuracy.\n''' if lang=='en' else '''\n## حساب مؤشر الغطاء النباتي تلقائيًا\n\nNDVI هو الاختيار الأول والافتراضي، وهو حاليًا المؤشر الوحيد المدعوم بمعادلة الانبعاثية والحرارة المطبقة. عند تفعيل المسار تحسب الأداة المؤشر من الأحمر والقريب من تحت الأحمر بعد المعايرة، وتحفظه في `Results/Spectral_Indices/Vegetation/NDVI` أو `NDVI_TOA` للمسار التشخيصي المناسب، ثم تقرأ الملف المحفوظ لاستخدامه فعليًا في الانبعاثية ومعادلة الحرارة. لا تضيف المؤشر مباشرة إلى درجة الحرارة. المؤشرات الأخرى تحتاج نماذج حرارية مبررة مستقلة.\n\nخيارات متقدمة اختيارية تسمح بإعادة استخدام مؤشر أو إشعاع محفوظ، أو تجاوز ثوابت بلانك المقروءة من بيانات الباند الحراري. لا تفترض الأداة ثوابت للمستشعر أو غلافًا جويًا شفافًا. تظهر المدخلات الجوية المحلية عند تفعيل هذا المسار فقط، وتظل معاملات الانبعاثية وحدود المؤشر المبررة مطلوبة عند غيابها.\n\nمرئية لاندسات القديمة المتاحة لا تكفي وحدها لحساب حرارة سطح مصححة دون المدخلات المساعدة؛ يظهر سبب الرفض صراحة. المنتج الحراري الرسمي الحديث يستخدم معايرته دون تصحيح ثان بمؤشر النبات. اختبار معادلات صناعية وقراءة المنتج الرسمي لا يثبتان دقة حرارة مقاسة ميدانيًا.\n''')
    path.write_text(path.read_text('utf-8')+prefix,'utf-8')

for lang in ('en','ar'):
    path=ROOT/f'documentation/{lang}/TOOL_UI_AND_WORKSPACE.md'
    extra=('''\n## Short filenames and study area\n\nAll seven tools expose optional Study Area Name, independently of the AOI polygon. Image names use `[study_]method_YYYYMMDD.tif` from acquisition metadata; temporal differences retain both dates. Processing level/TOA and full source IDs stay in method directories and metadata instead of the filename. Unknown acquisition dates are explicitly `UNDATED`. Windows-invalid characters are sanitized and the study label is bounded to 48 characters. Conflicts add short `_v02` versions; clips add `_CLIP`. RGB companion metadata shares the chosen version. A competing writer is rejected instead of overwriting another result. Cumulative report-index transaction/recovery and a clean-machine journey remain separate checks.\n\nGeological Color Composites uses a ready composition selector (AUTO default), instead of calculation checkboxes, manual channels or display/preview controls. Basic output is analytical RGB plus metadata/reports only. Existing enhanced files are retained.\n''' if lang=='en' else '''\n## أسماء الصور ومنطقة الدراسة\n\nتحتوي الأدوات السبع على اسم اختياري لمنطقة الدراسة مستقل عن مضلع القص. الاسم `[study_]method_YYYYMMDD.tif` يستخدم تاريخ الالتقاط؛ والتغير الزمني يحفظ تاريخي المرئيتين. يبقى مستوى المعالجة وهوية المصدر الكاملة في مجلد الطريقة والبيانات الوصفية. التاريخ المجهول يظهر `UNDATED`. تنقح رموز ويندوز غير الصالحة ويقتصر اسم المنطقة على 48 حرفًا. التعارض يضيف `_v02` والقص يضيف `_CLIP`. تتبع البيانات الوصفية للتركيب رقم نسخته. يرفض الكاتب المتزامن الكتابة فوق نتيجة موجودة؛ ولا يدعي ذلك اكتمال استعادة جميع فهارس التقارير بعد الانقطاع.\n\nتستخدم التراكيب اللونية الجيولوجية اختيار تركيب جاهز افتراضي تلقائي بدل مربعات الحساب والقنوات المخصصة وتحسينات العرض والمعاينة. تحفظ الصورة التحليلية والتقارير والبيانات الوصفية فقط، مع الاحتفاظ بالملفات المحسنة القديمة.\n''')
    path.write_text(path.read_text('utf-8')+extra,'utf-8')
    path=ROOT/f'documentation/{lang}/QUICK_START.md'
    extra=('\nGeological Color Composites is the seventh tool: select a ready composition (AUTO defaults to Landsat 8/9 7-5-3), rather than calculation checkboxes. No enhanced display or temporary preview is generated. Optional Study Area Name is available in all seven tools. See [composition guide](GEOLOGICAL_COLOR_COMPOSITES.md).\n' if lang=='en' else '\nالأداة السابعة للتراكيب اللونية الجيولوجية تستخدم اختيار تركيب جاهز، والاختيار التلقائي يبدأ بتركيب 7-5-3 للاندسات 8/9 بدل مربعات الحساب. لا تنشئ تحسينات أو معاينات تلقائية. اسم منطقة الدراسة اختياري في الأدوات السبع. راجع [دليل التراكيب](GEOLOGICAL_COLOR_COMPOSITES.md).\n')
    path.write_text(path.read_text('utf-8')+extra,'utf-8')

path=ROOT/'scientific_library/composites/support.json';doc=json.loads(path.read_text('utf-8'))
doc['native_ui']='Basic ready-recipe selector, AUTO default, analytical RGB only; enhanced/expert API retained only with explicit basic_output=False'
doc['output_policy']='Short study/recipe/acquisition-date analytical names; versioned Metadata/QA_Reports; no basic display or temporary preview'
doc['sensor_profiles']['LANDSAT_8_9_C2_L2']['validation']='r3 independent numerical/mask readback on supplied real Landsat9 C2 L2; native Pro/QGIS synthetic execution'
doc['sensor_profiles']['ASTER']['input']='Automatic reader incomplete; expert calibrated stack remains internal compatibility API, not exposed by basic native UI'
path.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n','utf-8')

path=ROOT/'CHANGELOG.md';old=path.read_text('utf-8')
entry='''## 1.0.6.dev0 — 2026-11-22 PLAN-0019 r3 local usability/science corrections

- Simplified native geological recipe selection; analytical RGB only, no enhanced display or temporary-preview controls. Pro restores its compatible existing user-site path on validation/execution after host path resets; no package installation.
- Short acquisition-date/study-area filenames across all seven tools; versioned RGB metadata and atomic raster commit preserve existing/orphan/concurrent results.
- NDVI is computed, saved and read back for the explicit thermal model. Metadata Planck constants replace fabricated defaults; real atmospheric/emissivity requirements remain gated. Official ST is never corrected twice.
- Removed the silent optical floor0.0001; preserve signed calibrated reflectance. Legacy arid QA retains medium/high cloud/snow exclusions, and shared decoding respects explicit mask modes.
- Supersedes the earlier 1.0.5.dev0 statements below about eliminating all holes, recovered rocks, zero NaN, and default atmospheric constants. Those statements are historical, not current scientific guarantees. NoData/NaN is correct for invalid pixels, and no field rock or temperature accuracy is established.
- تبسيط التراكيب والأسماء وحساب NDVI الفعلي، وإصلاح اعتماديات تشغيل الأداة وأقنعة السحب دون افتراض مدخلات جوية أو تغيير الانعكاس السالب. النتائج العددية لا تثبت صحة صخرية أو حرارية ميدانية.

'''
path.write_text(old.replace('# Change log\n\n','# Change log\n\n'+entry,1),'utf-8')

for lang,name in (('en','README.md'),('ar','README.ar.md')):
    path=ROOT/name;text=path.read_text('utf-8').replace('1.0.4.dev0',version)
    start=text.index('## Seven independent tools' if lang=='en' else '## ' ,text.index('## ')+1) if False else -1
    # Replace the prior overbroad feature/evidence block while keeping owner assets and project links.
    lines=text.splitlines();a=next(i for i,s in enumerate(lines) if s.startswith('## ') and ('Seven' in s or 'الأدوات' in s or 'أدوات' in s))
    b=next(i for i in range(a+1,len(lines)) if lines[i].startswith('## ') and ('Development' in lines[i] or 'التطوير' in lines[i]))
    block=('''## Seven independent tools

Spectral Indices, Surface Temperature, Thermal & Urban, Environmental & Drought, Geological & Mineral, Temporal Change and [Geological Color Composites](documentation/en/GEOLOGICAL_COLOR_COMPOSITES.md) share metadata discovery, QA, AOI, CRS and output rules. Eligibility depends on actual bands, product level and required inputs; a catalog entry is not universal sensor support.

Geological composites use ready recipes, AUTO default7-5-3 for Landsat8/9, and save analytical Float32 RGB without automatic enhanced display or temporary preview. Optional study labels produce short `[study_]method_YYYYMMDD.tif` names in all seven tools. Full provenance stays in metadata/reports; previous products are preserved.

NDVI is the first/default supported thermal vegetation driver: calculated from bands, saved and actually used. Real local atmosphere and justified emissivity inputs are required for Level-1 derivation. Official L2 ST is scaled once. Signed optical calibration is preserved; masks/invalid denominators correctly create NoData. QA modes trade exclusions, not prove recovered geology.

## Validation and evidence

Current evidence is tracked in [numbered reports](Reports/INDEX.md) and [project state](PROJECT_STATE.md). Independent r3 arithmetic/mask tests cover nine outputs from the two supplied L8 L1T/L9 L2 scenes. Native host execution, interactive GUI, field lithology/temperature and clean-machine installation remain distinct checks. No blanket sensor support, no universal geological colors, no zero-NoData or field-accuracy guarantee.
''' if lang=='en' else '''## الأدوات السبع

مؤشرات الأطياف، وحرارة السطح، والحرارة والعمران، والبيئة والجفاف، والجيولوجيا والمعادن، والتغير الزمني، و[التراكيب اللونية الجيولوجية](documentation/ar/GEOLOGICAL_COLOR_COMPOSITES.md). تشترك في اكتشاف البيانات والجودة والقص والإحداثيات والمخرجات. يتحدد الحساب بتوافر الباندات ومستوى المنتج والمدخلات اللازمة، ولا يعني وجوده بالدليل أنه يعمل على كل مستشعر.

التراكيب باختيار وصفة جاهزة؛ الاختيار التلقائي يستخدم 7-5-3 للاندسات8/9. تحفظ صورة تحليلية ثلاثية الباندات دون تحسينات أو معاينات تلقائية. اسم منطقة الدراسة اختياري في الأدوات السبع، والاسم القصير `[study_]method_YYYYMMDD.tif` مع حفظ هوية المصدر والمعادلات بالتقارير، والاحتفاظ بالنتائج السابقة.

NDVI أول وافتراضي المدخلات النباتية المدعومة في النموذج الحراري: يحسب من الباندات ويحفظ ويستخدم فعليًا. تتطلب مرئيات المستوى الأول مدخلات جوية ومعاملات انبعاثية مبررة؛ والمنتج الحراري الرسمي يعاير مرة واحدة. تحفظ قيم الانعكاس السالبة الصحيحة؛ وتصبح البكسلات المحجوبة والمقامات غير الصالحة بلا بيانات. تغيير قناع الجودة لا يثبت استعادة صخور صحيحة.

## التحقق والأدلة

راجع [التقارير المرقمة](Reports/INDEX.md) و[حالة المشروع](PROJECT_STATE.md). غطت المراجعة العددية المستقلة تسع نتائج من المرئيتين القديمة والحديثة المتاحتين. تشغيل المضيف الأصلي مختلف عن الواجهة التفاعلية والدقة الميدانية للصخور والحرارة والتثبيت النظيف. لا ضمان بدعم كل المستشعرات أو ألوان جيولوجية عامة أو غياب البيانات المحجوبة.
''')
    lines[a:b]=block.strip().splitlines()+[''];text='\n'.join(lines)+'\n'
    if lang=='en':text=text.replace('No calculations are selected by default.','Calculation boxes start empty except the basic geological recipe selector, whose default is AUTO.')
    path.write_text(text,'utf-8')

path=ROOT/'documentation/project/DECISIONS.md'
path.write_text(path.read_text('utf-8')+'''
## 2026-11-22 authorized usability execution — PLAN-0019 r3

- D-034: Latest user execution request authorizes the discussed basic ready-composition UI, short study/method/acquisition-date names, automatic saved NDVI thermal input and independent real-data reviewer after implementation. D-031's public enhanced-display/preview controls are deferred. Basic recipes apply necessary metadata calibration/QA automatically and record TOA explicitly; no atmospheric correction is implied. Additional vegetation drivers require their own justified thermal equations. Retain actual sensor/field/host evidence limits and old results.

اعتمد المستخدم تنفيذ التبسيط ثم المراجعة بإيجنت مستقل على مرئيات الاختبار. أُجلت تحسينات العرض والمعاينة، وتبقى المعايرة والجودة والتوثيق العلمي ضرورية. لا تعوض سهولة الواجهة غياب بيانات الغلاف الجوي أو التحقق الحقلي.
''','utf-8')
for lang,name in (('en','PROJECT_SPECIFICATION.md'),('ar','PROJECT_SPECIFICATION_AR.md')):
    path=ROOT/'documentation/project'/name
    addition=('''\n## Approved usability clarification — 2026-11-22 (D-034, PLAN-0019 r3)\n\nThe basic Geological Color Composites interface uses one ready recipe selector, AUTO default, without enhanced-display/custom-channel/temporary-preview controls. Necessary metadata calibration and QA remain automatic; TOA is reported distinctly from SR. All seven tools expose optional Study Area Name and short acquisition-date product names, retaining full provenance outside the filename. NDVI is calculated, saved and used when the supported local thermal model is enabled; other vegetation indices require separate validated equations. No guessed atmosphere or second correction to official ST. Independent testing uses the supplied imagery and cannot certify unavailable sensor products, field truth or unobserved GUI/clean-install criteria. Original scientific and non-destructive requirements remain.\n''' if lang=='en' else '''\n## توضيح استخدام معتمد — 2026-11-22 (D-034، PLAN-0019 r3)\n\nواجهة التراكيب المبسطة تستخدم اختيار وصفة جاهزة افتراضي تلقائي، دون تحسينات العرض والقنوات المخصصة والمعاينة المؤقتة. تظل المعايرة والجودة تلقائيتين ويوثق انعكاس أعلى الغلاف الجوي منفصلًا عن انعكاس السطح. اسم منطقة الدراسة اختياري في الأدوات السبع والأسماء قصيرة بتاريخ الالتقاط مع حفظ المصدر الكامل بالتقارير. يحسب NDVI ويحفظ ويستخدم عند تفعيل النموذج الحراري المحلي؛ وتحتاج المؤشرات الأخرى معادلات مثبتة مستقلة. لا يفترض الغلاف الجوي ولا يصحح المنتج الحراري الرسمي مرتين. المراجعة على المرئيات المتاحة لا تعتمد مستشعرات غائبة أو صحة ميدانية أو واجهة وتثبيتًا لم يشاهدا. تبقى الاشتراطات العلمية وحفظ البيانات الأصلية سارية.\n''')
    path.write_text(path.read_text('utf-8')+addition,'utf-8')
print('Synchronized local development docs/version',version)
