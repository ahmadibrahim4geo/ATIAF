from pathlib import Path
import json,hashlib,shutil,re
ROOT=Path(__file__).resolve().parents[5];E=Path(__file__).parent
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
receipt=json.loads((E.parent/'parent_corroboration.json').read_text('utf-8'))
for name,sha in receipt['final_source_sha256'].items():assert digest(ROOT/name)==sha,name
for name,data in receipt['packages'].items():assert digest(Path(name))==data['sha256'],name
review=json.loads((E.parent/'reviewer/review_20261122_155038_afb415/review_results.json').read_text('utf-8'))
for name,old in review['source_files_before'].items():
    st=Path(name).stat();assert dict(size=st.st_size,mtime_ns=st.st_mtime_ns)==old,name
for name,sha in review['metadata_hashes'].items():assert digest(Path(name))==sha,name
for name in ['index.html','documentation/index.html']:
    s=(ROOT/name).read_text('utf-8')
    for placeholder in ['__DOC_BASE__','__PORTAL_CSS__','__PORTAL_JS__','__VERSION__','__CALCULATIONS__']:assert placeholder not in s
    assert '<label for="search"' in s and 'prefers-reduced-motion:reduce' in s
    assert 'awaiting tool approval' in s and 'في انتظار اعتماد الأدوات' in s
    assert not re.search(r'<(?:script|link)[^>]+(?:src|href)=["\']https?://',s)
    assert 'fonts.googleapis' not in s and '@import' not in s
    assert '0035_usability_real_imagery_review_and_local_delivery.md' in s
    assert 'data-i18n="illustrationCaption"' in s
logs=['browser_design_retry.txt','browser_root_final.txt'];browser=[]
for name in logs:
    text=(E/name).read_text('utf-8')
    rows=[json.loads(line[line.index('{'):]) for line in text.splitlines() if '{' in line]
    assert len(rows)==4 and all(r['allPass'] for r in rows),name
    browser.append(dict(log=name,viewports=[r['viewport'] for r in rows],all_pass=True))
source=ROOT/'dist/documentation-check-1795365206130'
for name in ['desktop.png','desktop-en.png','desktop-tools.png','desktop-library.png','desktop-verification.png','mobile.png','mobile-en.png','mobile-library.png']:
    target=E/name
    if target.exists():assert digest(target)==digest(source/name)
    else:shutil.copyfile(source/name,target)
def luminance(hex):
    values=[int(hex[i:i+2],16)/255 for i in (0,2,4)]
    linear=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in values]
    return sum(x*w for x,w in zip(linear,(.2126,.7152,.0722)))
contrasts={}
for name,fg,bg in [('body','102d3c','f4f6f4'),('muted','526674','f4f6f4'),('button','ffffff','102d3c'),('link','075a7a','ffffff'),('gated','815824','fff6e7'),('dark-secondary','c4d6df','102d3c')]:
    a,b=sorted([luminance(fg),luminance(bg)]);ratio=(b+.05)/(a+.05);assert ratio>=4.5;contrasts[name]=round(ratio,2)
summary=dict(scope='Portal visual redesign only; broader PLAN-0019 remains Active/partial',status='verified',
    browser=browser,targeted_text_contrast_ratios=contrasts,runtime_and_packages_unchanged=True,
    visuals='Parent inspected Arabic/English hero, tools, library and evidence screenshots; owner images unchanged, no scientific result invented',
    accessibility_limits='Targeted keyboard/focus/labels/reduced-motion/contrast/reflow checks, not a full WCAG or screen-reader certification. Browser text enlargement beyond tested viewport reflow not separately measured.',
    publication='Not performed; explicit owner approval/publication hold unchanged')
(E/'verification.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n','utf-8')
statements=[('V1','Coherent scientific layout and original owner imagery, with honest evidence limits','desktop.png'),
 ('V2','EN/AR, seven tools,65 methods, search/filter/reset/card navigation and native Enter details work','browser_design_retry.txt'),
 ('V3','No horizontal overflow on1400/390/375/844 viewports; visible focus, labels, reduced motion and selected text contrast checks pass','verification.json'),
 ('V4','Root and documentation index have correct dynamic guide paths and inline offline CSS/JS without CDN/fonts','browser_root_final.txt'),
 ('V5','Runtime, packages, source scenes and publication boundary remain untouched by the design phase','verification.json')]
plan=dict(request_id='PLAN-0019-PORTAL-REDESIGN-20261122',revision='r3-visual',tasks=[dict(id='PLAN-0019-PORTAL',acceptance_criteria=[s for _,s,_ in statements])])
proof=dict(schema_version='1.0',request_id=plan['request_id'],task_id='PLAN-0019-PORTAL',revision='r3-visual',overall_status='verified',criteria=[dict(id=i,statement=s,status='verified',evidence=[dict(type='artifact_readback',reference=r,observed='Observed design/readback check passed; broader scientific plan is not closed',result='pass',revision='r3-visual')]) for i,s,r in statements])
(E/'acceptance.json').write_text(json.dumps(plan,indent=2)+'\n','utf-8');(E/'doneproof.json').write_text(json.dumps(proof,indent=2)+'\n','utf-8')
print('PASS: both portals, eight browser viewport runs, selected contrast ratios, no external runtime assets; original tool/package hashes unchanged')
print(json.dumps(contrasts))
