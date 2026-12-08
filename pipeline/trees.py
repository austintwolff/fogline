import json, urllib.request, sys
from shapely.geometry import shape, Point
from shapely.strtree import STRtree
nb=json.load(open("data/neighborhoods.geojson")); names=[f["properties"]["nhood"] for f in nb["features"]]; geoms=[shape(f["geometry"]).buffer(0) for f in nb["features"]]; tree=STRtree(geoms)
cnt={n:0 for n in names}; off=0; total=0
while True:
    url=f"https://data.sfgov.org/resource/tkzw-k3nq.json?$select=latitude,longitude&$where=latitude IS NOT NULL AND qlegalstatus='DPW Maintained' OR qlegalstatus='Permitted Site'&$limit=50000&$offset={off}"
    url=f"https://data.sfgov.org/resource/tkzw-k3nq.json?$select=latitude,longitude&$where=latitude IS NOT NULL&$limit=50000&$offset={off}"
    rows=json.loads(urllib.request.urlopen(url.replace(" ","%20"),timeout=300).read())
    if not rows: break
    for r in rows:
        try: p=Point(float(r["longitude"]),float(r["latitude"]))
        except: continue
        for i in tree.query(p):
            if geoms[i].contains(p): cnt[names[i]]+=1; break
    total+=len(rows); off+=50000; print("rows",total,flush=True)
json.dump(cnt,open("data/trees.json","w"),indent=1); print({k:cnt[k] for k in ["Mission","Sunset/Parkside","Pacific Heights","Noe Valley"]})
