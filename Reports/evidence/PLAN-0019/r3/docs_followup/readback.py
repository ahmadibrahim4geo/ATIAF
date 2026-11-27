from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[5];E=Path(__file__).parent
checks={}
for name in ('README.md','README.ar.md','index.html','documentation/index.html'):
    text=(ROOT/name).read_text('utf-8')
    assert '0035_usability_real_imagery_review_and_local_delivery.md' in text
    assert '203' in text and '1.0.6.dev0' in text and 'NDVI' in text and 'main' in text
    if name.endswith('.html'):
        assert 'id="updates"' in text and 'Seven independent tools' in text and 'سبع أدوات مستقلة' in text
        assert 'eliminating white holes' not in text and 'support verified on real scenes' not in text
        assert 'Publication awaits owner approval' in text
    checks[name]='pass'
receipt=json.loads((E.parent/'parent_corroboration.json').read_text('utf-8'))
for name,sha in receipt['final_source_sha256'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==sha,name
for name,data in receipt['packages'].items():assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==data['sha256'],name
proof=dict(status='verified',scope='README/portal documentation only; scientific/native plan remains partial',
    readback=checks,runtime_source_unchanged=True,existing_package_hashes_unchanged=True,
    publication='Not performed; owner approval AND separate explicit publish-to-main instruction required',
    browser='Existing offline desktop/mobile EN/AR portal check exit0; browser.txt',
    structure='Existing local file/JSON/link validation exit0; structure.txt')
(E/'readback.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n','utf-8')
print('PASS: four documentation entry points, corrected support/evidence text, runtime source and packages unchanged')
