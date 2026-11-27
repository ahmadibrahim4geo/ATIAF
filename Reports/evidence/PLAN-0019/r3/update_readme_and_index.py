"""Local documentation followup; never invokes Git publication or changes packages."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[4]
report='Reports/0035_usability_real_imagery_review_and_local_delivery.md'
for name,lang in [('README.md','en'),('README.ar.md','ar')]:
    p=ROOT/name;text=p.read_text('utf-8')
    anchor='## At a glance' if lang=='en' else '## المشروع في نظرة'
    block=('''## Latest local changes — awaiting approval

Version **1.0.6.dev0** is available locally for tool review. **Publication is on hold until the owner approves the tools and explicitly instructs a push to `main`.** Local documentation/test success does not mean user acceptance or a published update.

- **Geological Color Composites:** one ready recipe selector; AUTO uses Landsat 8/9 7-5-3. Analytical three-band RGB only; contrast/gamma/saturation enhancements and temporary previews are deferred.
- **Output names:** optional study label in all seven tools; short names such as `Fayoum_753_20140822.tif` and `NDVI_20261105.tif`. Full scene/procedure provenance remains in metadata/reports; earlier products are preserved.
- **Surface temperature:** NDVI is computed from bands, saved and actually used by the supported emissivity/RTE model. Atmospheric inputs are required when the method needs them; official Level-2 ST is not corrected twice.
- **Pro and quality fixes:** dependency loading at tool invocation, corrected legacy cloud-confidence masking, and protection for existing rasters/companion metadata.

Observed verification: **203 headless tests, 10 native Pro tests and 13 native QGIS tests passed.** Independent numerical review covered **nine products on the supplied legacy L8 and modern L9 scenes**. Native Pro legacy RGB and Iron Oxide matched the independent reference at every pixel with identical QA settings. These checks do not establish field lithology/temperature accuracy, real Sentinel-2/ASTER support, a clean installation or a completed interactive Pro journey.

See [delivery report 0035](Reports/0035_usability_real_imagery_review_and_local_delivery.md) and [current project state](PROJECT_STATE.md). Refresh/reopen tool dialogs after updating the local source. Existing ZIP/wheel files remain the immutable builds recorded in report 0035; this documentation followup does not replace them.

''' if lang=='en' else '''## آخر التعديلات المحلية — في انتظار الاعتماد

النسخة **1.0.6.dev0** متاحة محليًا لتجربة الأدوات. **الرفع متوقف حتى يعتمد صاحب المشروع الأدوات ويطلب صراحة الرفع على الفرع `main`.** نجاح التوثيق والاختبارات لا يعني اعتماد المستخدم أو نشر التحديث.

- **التراكيب اللونية الجيولوجية:** اختيار تركيب جاهز؛ الاختيار التلقائي يستخدم 7-5-3 للاندسات 8/9. الناتج صورة تحليلية ثلاثية الباندات؛ تحسينات التباين وجاما والتشبع والمعاينات المؤقتة مؤجلة.
- **أسماء النتائج:** اسم منطقة الدراسة اختياري في الأدوات السبع، مع أسماء قصيرة مثل `Fayoum_753_20140822.tif` و`NDVI_20261105.tif`. تبقى هوية المصدر والمعالجة بالتقارير والبيانات الوصفية وتحفظ النتائج السابقة.
- **حرارة السطح:** يحسب NDVI من الباندات ويحفظ ويستخدم فعليًا في نموذج الانبعاثية والحرارة المدعوم. تظل المدخلات الجوية مطلوبة عندما تحتاجها الطريقة؛ ولا يصحح المنتج الحراري الرسمي مرتين.
- **إصلاحات التشغيل والجودة:** تحميل الاعتماديات عند استدعاء الأداة في Pro، وتصحيح استبعاد ثقة السحب في المرئية القديمة، وحماية الصور والبيانات الوصفية السابقة.

التحقق المسجل: نجاح **203 اختبارات برمجية، و10 اختبارات داخل Pro، و13 داخل QGIS**. غطت المراجعة العددية المستقلة **تسع نتائج على مرئيتي لاندسات القديمة والحديثة المتاحتين**. تطابقت نتائج RGB وIron Oxide من Pro على المرئية القديمة مع المرجع المستقل بكسلًا ببكسل عند توحيد الجودة. لا يثبت ذلك دقة صخرية أو حرارية ميدانية، أو دعم مرئيات سنتينل-2 وأستر الحقيقية، أو تثبيتًا نظيفًا، أو اكتمال تجربة نافذة Pro التفاعلية.

راجع [تقرير التسليم 0035](Reports/0035_usability_real_imagery_review_and_local_delivery.md) و[حالة المشروع](PROJECT_STATE.md). أعد فتح الأدوات وتحديث صندوق الأدوات بعد تحديث المصدر المحلي. تبقى حزم ZIP وwheel السابقة محفوظة كما سجلها التقرير؛ تحديث التوثيق الحالي لا يستبدلها.

''')
    assert anchor in text;text=text.replace(anchor,block+anchor,1)
    if lang=='en':
        text=text.replace('AUTO default7-5-3 for Landsat8/9','AUTO default 7-5-3 for Landsat 8/9')
        text=text.replace('Legacy imagery/output audit1.0.6.dev0:', 'Historical legacy imagery/output audit (report0029):')
    else:
        text=text.replace('تدقيق المنتجات القديمة والمخرجات في1.0.6.dev0:', 'التدقيق التاريخي للمنتجات القديمة والمخرجات (التقرير0029):')
    p.write_text(text,'utf-8')

p=ROOT/'documentation/site_template.html';text=p.read_text('utf-8')
section='''<section class="section" id="updates"><h2 data-i18n="updatesTitle"></h2><p data-i18n="approvalHold"></p><ul><li data-i18n="updateComposite"></li><li data-i18n="updateNames"></li><li data-i18n="updateThermal"></li><li data-i18n="updateRuntime"></li></ul><p data-i18n="currentTests"></p><p><a href="../Reports/0035_usability_real_imagery_review_and_local_delivery.md" data-i18n="deliveryReport"></a> · <a class="guide" data-page="GEOLOGICAL_COLOR_COMPOSITES" href="ar/GEOLOGICAL_COLOR_COMPOSITES.html" data-i18n="compositesGuide"></a></p></section>
'''
anchor='<section class="section" id="installation">'
assert text.count(anchor)==1;text=text.replace(anchor,section+anchor,1)
replacement={
 'notice':[
  'نسخة تطوير محلية في انتظار اعتماد الأدوات. لن يرفع هذا التحديث إلى الفرع الرئيسي قبل اعتماد صاحب المشروع وطلبه الصريح بالنشر.',
  'Local development build awaiting tool approval. Publishing to main is on hold until the owner approves the tools and explicitly requests publication.'],
 'toolsTitle':['سبع أدوات مستقلة','Seven independent tools'],
 'toolsSubtitle':['الحسابات باختيار صريح؛ التراكيب الجيولوجية تبدأ بوصفة تلقائية','Explicit calculation choices; geological composites default to AUTO'],
 'evidenceScope':[
  'تغطي الأدلة الحالية مرئيتي لاندسات 8 القديمة ولاندسات 9 الحديثة المتاحتين. تراكيب سنتينل-2 تجريبية، وقارئ أستر التلقائي غير مكتمل. لا يعني تقليل البكسلات المحجوبة إثبات صخور صحيحة. تبقى الدقة الميدانية والتثبيت النظيف والتجربة التفاعلية الكاملة فحوصًا منفصلة.',
  'Current real-data evidence covers the supplied legacy Landsat 8 and modern Landsat 9 scenes. Sentinel-2 recipes remain experimental; automatic ASTER reading is incomplete. Fewer masked pixels do not establish recovered geology. Field accuracy, clean installation and full interactive journeys remain separate checks.']}
for key,values in replacement.items():
    i=[0]
    def sub(match):
        value=values[i[0]];i[0]+=1;return key+":'"+value+"'"
    text,n=re.subn(key+r":'[^']*'",sub,text);assert n==2,(key,n)
extra='''Object.assign(strings.ar,{updatesTitle:'آخر التعديلات المحلية',approvalHold:'التعديلات جاهزة للتجربة المحلية فقط. ينتظر الرفع اعتماد صاحب المشروع للأدوات ثم أمرًا صريحًا بالنشر على main.',updateComposite:'التراكيب الجيولوجية: وصفة جاهزة، والافتراضي 7-5-3 للاندسات 8/9، وصورة RGB تحليلية دون تحسينات أو معاينات تلقائية.',updateNames:'اسم منطقة الدراسة اختياري في الأدوات السبع؛ اسم الصورة قصير ويحتوي الطريقة وتاريخ الالتقاط، مع حفظ المصدر الكامل بالتقارير.',updateThermal:'NDVI يحسب من الباندات ويحفظ ويستخدم فعليًا في نموذج الحرارة المدعوم. لا افتراض لمدخلات جوية ناقصة ولا تصحيح ثان للمنتج الحراري الرسمي.',updateRuntime:'إصلاح تحميل اعتماديات Pro، واستبعاد ثقة السحب في المرئية القديمة، وحماية النتائج والبيانات الوصفية السابقة.',currentTests:'نجح 203 اختبارات برمجية و10 داخل Pro و13 داخل QGIS؛ وراجعت عملية مستقلة تسع نتائج حقيقية. تطابقت نتائج Pro للتراكيب وأكسيد الحديد بكسلًا ببكسل مع المرجع عند توحيد الجودة. هذه أدلة عددية وليست اعتمادًا ميدانيًا أو اعتماد المستخدم.',deliveryReport:'تقرير التحقق 0035',compositesGuide:'دليل التراكيب المبسطة'});
Object.assign(strings.en,{updatesTitle:'Latest local changes',approvalHold:'Available for local tool review only. Publication awaits owner approval of the tools and a separate explicit instruction to publish to main.',updateComposite:'Geological composites: a ready recipe selector, default Landsat 8/9 7-5-3, analytical RGB without automatic enhancement or temporary previews.',updateNames:'Optional study labels in all seven tools; short method/acquisition-date image names with full source provenance retained in reports.',updateThermal:'NDVI is computed from bands, saved and actually used by the supported thermal model. No guessed atmosphere or second correction to official ST.',updateRuntime:'Fixed Pro dependency loading, legacy cloud-confidence exclusions and preservation of previous rasters and metadata.',currentTests:'203 headless, 10 native Pro and 13 native QGIS tests passed; independent review checked nine real products. Native Pro RGB and Iron Oxide matched the reference pixel for pixel with matching QA. Numerical evidence is separate from field validation and user acceptance.',deliveryReport:'Verification report 0035',compositesGuide:'Simple composition guide'});
'''
anchor='const gated=new Set('
assert text.count(anchor)==1;text=text.replace(anchor,extra+anchor,1)
p.write_text(text,'utf-8')
# Keep the followup after the pre-existing delivery text, not inside its heading.
p=ROOT/'Development_Plans/Active/PLAN-0019_Legacy_Imagery_and_Geological_Outputs_Audit.md'
text=p.read_text('utf-8');start=text.index('#### Documentation followup and publication hold')
end=text.index('\nImplementation delivered as local1.0.6.dev0',start)
block=text[start:end];text=text[:start]+text[end:];p.write_text(text.rstrip()+'\n\n'+block.strip()+'\n','utf-8')
print('Updated EN/AR READMEs and portal source; publication hold explicit; runtime/packages unchanged')
