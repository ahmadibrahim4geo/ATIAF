"""Read-only exact interpreter/package origins; never installs packages or edits paths."""
import sys,site,importlib.util,json
modules={}
for name in ('rasterio','shapely','pyproj','numpy','arcpy'):
    spec=importlib.util.find_spec(name)
    modules[name]=spec.origin if spec else None
print(json.dumps(dict(executable=sys.executable,version=sys.version,prefix=sys.prefix,
    user_site=site.getusersitepackages(),user_site_enabled=site.ENABLE_USER_SITE,modules=modules),indent=2))
