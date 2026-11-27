"""Dependency-free contract for the simple native geological composition tool."""
from atiaf_core.composites.registry import PRESETS


def basic_request(options=None):
    options=dict(options or {})
    name=options.get('geological_preset') or 'AUTO'
    if name=='AUTO': selected=['DIRECT_RGB']
    else:
        recipe=next((p for p in PRESETS if p['id']==name),None)
        if recipe is None: raise ValueError('Composite unknown geological recipe')
        selected=[name]
        options['allow_experimental']=recipe['status']=='experimental'
    options.update(basic_output=True,save_display=False,preview_only=False,allow_toa=True)
    return selected,options
