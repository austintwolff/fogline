import json, urllib.request, time, statistics
from shapely.geometry import shape, Point
nb = json.load(open("data/neighborhoods.geojson"))
out={}
for f in nb["features"]:
    g=shape(f["geometry"]); name=f["properties"]["nhood"]
    minx,miny,maxx,maxy=g.bounds
    # ~250m grid, cap 100 points
    step=0.0025; cand=[]
    y=miny+step/2
    while y<maxy:
        x=minx+step/2
        while x<maxx:
            if g.contains(Point(x,y)): cand.append((y,x))
            x+=step
        y+=step
    if len(cand)>100:
        k=len(cand)/100; cand=[cand[int(i*k)] for i in range(100)]
    if not cand:
        p=g.representative_point(); cand=[(p.y,p.x)]
    url="https://api.open-meteo.com/v1/elevation?latitude=%s&longitude=%s"%(",".join("%.4f"%p[0] for p in cand),",".join("%.4f"%p[1] for p in cand))
    for a in range(5):
        try: e=json.loads(urllib.request.urlopen(url,timeout=60).read())["elevation"]; break
        except Exception as ex: print("retry",ex); time.sleep(3)
    e=[v for v in e if v is not None]
    # local relief: mean abs diff between consecutive grid samples (same row neighbors ~250m apart)
    diffs=[abs(e[i]-e[i-1]) for i in range(1,len(e))]
    out[name]={"n":len(e),"mean_m":round(statistics.mean(e),1),"sd_m":round(statistics.pstdev(e),1) if len(e)>1 else 0,
               "range_m":round(max(e)-min(e),1),"mean_step_m":round(statistics.mean(diffs),1) if diffs else 0}
    print(name,out[name]); time.sleep(0.3)
json.dump(out,open("data/elev2.json","w"),indent=1)
