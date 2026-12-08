import json, urllib.request, time, statistics
from shapely.geometry import shape, Point
nb = json.load(open("data/neighborhoods.geojson")); d=json.load(open("data/elev2.json")); bad=json.load(open("data/elev_bad.json"))
for f in nb["features"]:
    name=f["properties"]["nhood"]
    if name not in bad: continue
    g=shape(f["geometry"]); minx,miny,maxx,maxy=g.bounds; step=0.0025; cand=[]
    y=miny+step/2
    while y<maxy:
        x=minx+step/2
        while x<maxx:
            if g.contains(Point(x,y)): cand.append((y,x))
            x+=step
        y+=step
    if len(cand)>100: k=len(cand)/100; cand=[cand[int(i*k)] for i in range(100)]
    url="https://api.open-meteo.com/v1/elevation?latitude=%s&longitude=%s"%(",".join("%.4f"%p[0] for p in cand),",".join("%.4f"%p[1] for p in cand))
    e=None
    for a in range(8):
        try: e=json.loads(urllib.request.urlopen(url,timeout=60).read())["elevation"]; break
        except Exception as ex: print("retry",name,ex); time.sleep(8)
    if e is None: print("FAILED",name); continue
    e=[v for v in e if v is not None]; diffs=[abs(e[i]-e[i-1]) for i in range(1,len(e))]
    d[name]={"n":len(e),"mean_m":round(statistics.mean(e),1),"sd_m":round(statistics.pstdev(e),1),"range_m":round(max(e)-min(e),1),"mean_step_m":round(statistics.mean(diffs),1) if diffs else 0}
    print(name,d[name]); time.sleep(3)
json.dump(d,open("data/elev2.json","w"),indent=1)
