const gated=new Set(['TCB','TCG','TCW','NDWI_GAO','EMISSIVITY_NDVI','SUHI','TVDI','VCI_TCI_VHI','ASTER_QUARTZ','ASTER_CARBONATE','ASTER_MAFIC']);
const folderNames=['atiaf_core/','ArcGIS Pro Tools/','QGIS Tools/','documentation/','scientific_library/','tools/','Development_Plans/ · Reports/'];
const icons=[
 '<path d="M3 17l4-7 4 4 5-10 5 8M3 21h18"/>',
 '<path d="M10 4a2 2 0 0 1 4 0v10a4 4 0 1 1-4 0V4zM12 8v9M17 5h3M17 9h2"/>',
 '<path d="M3 21V9h6v12M9 21V3h7v18M16 21V12h5v9M2 21h20M12 7h1M12 11h1M5 13h1"/>',
 '<path d="M4 19C3 9 8 4 20 3c0 12-5 18-13 17M6 18L16 8M11 13h6M10 14V8"/>',
 '<path d="M2 20L9 6l5 8 3-5 5 11H2zM6 13l3 2 3-2M15 17l3 1"/>',
 '<path d="M3 7h16l-4-4M21 17H5l4 4M19 7l-4 4M5 17l4-4"/>',
 '<path d="M2 7l10-5 10 5-10 5L2 7zM3 12l9 5 9-5M3 17l9 5 9-5"/>'
];
const examples=[['NDVI','MNDWI','NBR'],['LST','NDVI → ε'],['UTFVI','HOTSPOTS'],['ALBEDO','TVDI*'],['IRON OXIDE','CLAY'],['ΔNDVI','ΔNBR','ΔLST'],['7 · 5 · 3','CRC1','CRC2']];
const guidePages={geological_composites:'GEOLOGICAL_COLOR_COMPOSITES',surface_temperature:'SURFACE_TEMPERATURE'};
const documentationBase='__DOC_BASE__';
let lang='ar';
const el=id=>document.getElementById(id);
function node(tag,cls,text){const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n;}
function icon(markup){const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('aria-hidden','true');svg.innerHTML=markup;return svg;}
function toolTitle(key){return tools[key][lang==='ar'?1:0].replace(/^\d+\.\s*/, '');}
function guide(key){return documentationBase+lang+'/'+(guidePages[key]||'INDICATORS_CATALOG')+'.html'+(guidePages[key]?'':'#'+key);}
function renderTools(){
 const s=strings[lang];
 el('toolCards').replaceChildren(...Object.keys(tools).map((key,i)=>{
  const c=node('article','tool-card'+(key==='geological_composites'?' featured':''));
  const top=node('div','tool-top'),badge=node('span','tool-icon');badge.append(icon(icons[i]));top.append(badge,node('span','number','T0'+(i+1)));c.append(top);
  const copy=node('div','tool-copy');copy.append(node('h3','',toolTitle(key)),node('p','',s.toolDescriptions[i]));c.append(copy);
  const chips=node('div','tool-examples');examples[i].forEach(v=>chips.append(node('code','',v)));c.append(chips);
  const links=node('div','tool-links');const a=node('a','',s.toolGuide);a.href=guide(key);
  const browse=node('button','',s.browseMethods);browse.type='button';browse.append(icon('<path d="M7 12h10M13 8l4 4-4 4"/>'));browse.querySelector('svg').style.cssText='width:14px;height:14px';
  browse.setAttribute('aria-label',s.browseMethods+' — '+toolTitle(key));
  browse.addEventListener('click',()=>{el('toolFilter').value=key;el('search').value='';filter();el('library').scrollIntoView({block:'start'});el('search').focus({preventScroll:true});});
  links.append(a,browse);c.append(links);return c;
 }));
}
function render(){
 const s=strings[lang];document.documentElement.lang=lang;document.documentElement.dir=lang==='ar'?'rtl':'ltr';
 document.querySelectorAll('[data-i18n]').forEach(n=>n.textContent=s[n.dataset.i18n]||'');
 el('language').textContent=lang==='ar'?'English':'العربية';
 document.querySelectorAll('.guide').forEach(a=>a.href=documentationBase+lang+'/'+a.dataset.page+'.html');
 el('flow').replaceChildren(...s.flow.map(t=>node('div','',t)));renderTools();
 const selected=el('toolFilter').value;
 el('toolFilter').replaceChildren(new Option(s.all,''),...Object.keys(tools).map(k=>new Option(toolTitle(k),k)));el('toolFilter').value=selected;
 el('search').placeholder=s.placeholder;
 el('folders').replaceChildren(...folderNames.map((name,i)=>{const tr=node('tr');const td=node('td');td.append(node('code','',name));tr.append(td,node('td','',s.folders[i]));return tr;}));
 accessibleLabels();filter();
}
function detail(container,label,value){if(!value)return;const p=node('p');if(label)p.append(node('span','detail-label',label));p.append(document.createTextNode(value));container.append(p);}
function filter(){
 const s=strings[lang],query=el('search').value.trim().toLocaleLowerCase(),tool=el('toolFilter').value,cards=[];
 Object.entries(catalogData).forEach(([key,rows])=>{
  if(tool&&key!==tool)return;
  rows.forEach(r=>{
   if(query&&!JSON.stringify(r).toLocaleLowerCase().includes(query))return;
   const c=node('article','method-card'),head=node('div','method-top');
   head.append(node('code','method-id',r.id),node('span','tag'+(gated.has(r.id)?' gated':''),gated.has(r.id)?s.gatedShort:s.conditionalShort));c.append(head);
   c.append(node('h3','',r[lang]),node('p','method-family',toolTitle(key)));
   if(r.formula)c.append(node('code','formula',r.formula));
   const details=node('details'),summary=node('summary','',s.scientificDetails);details.append(summary);
   if(r.roles)detail(details,s.bandLabel,r.roles.join(' · '));
   if(r.interpretation){const d=r.interpretation[lang];detail(details,s.meaningLabel,d.meaning);detail(details,s.unitsLabel,[d.units,d.range].filter(Boolean).join(' · '));detail(details,s.limitsLabel,d.caution);if(r.interpretation.educational_examples)detail(details,'',r.interpretation.educational_examples[lang]);}
   if(r.citation)detail(details,s.referenceLabel,r.citation);
   const a=node('a','',s.methodGuide);a.href=guide(key);details.append(a);c.append(details);cards.push(c);
  });
 });
 el('catalog').replaceChildren(...cards);
 if(!cards.length){const empty=node('div','empty-state');empty.append(node('h3','',s.noResults),node('p','',s.noResultsHelp));el('catalog').append(empty);}
 el('count').textContent=cards.length+' '+s.found;
 el('resetFilter').hidden=!query&&!tool;
}
function accessibleLabels(){
 const ar=lang==='ar';el('search').setAttribute('aria-label',ar?'البحث داخل دليل الحسابات':'Search the calculation guide');el('toolFilter').setAttribute('aria-label',ar?'تصفية الدليل حسب الأداة':'Filter guide by tool');
 document.querySelector('nav').setAttribute('aria-label',ar?'التنقل الرئيسي':'Main navigation');document.querySelector('.metrics').setAttribute('aria-label',ar?'نظرة عامة على المشروع':'Project overview');
 document.querySelector('.banner').alt=ar?'رسم توضيحي لخطوات الإدخال والمعالجة والإخراج في أطياف':'Illustrative ATIAF input, processing and output workflow';
 document.querySelector('.logo').alt=ar?'شعار أطياف':'ATIAF logo';document.title=ar?'أطياف — التحليل الطيفي الموثّق':'ATIAF — Traceable spectral analysis';
}
el('methodTotal').textContent=Object.values(catalogData).reduce((count,rows)=>count+rows.length,0);
el('language').addEventListener('click',()=>{lang=lang==='ar'?'en':'ar';render();});
el('search').addEventListener('input',filter);el('toolFilter').addEventListener('change',filter);
el('resetFilter').addEventListener('click',()=>{el('search').value='';el('toolFilter').value='';filter();el('search').focus();});
render();
