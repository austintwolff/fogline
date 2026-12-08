import json, urllib.request, time, math
from shapely.geometry import shape, Point
nb = json.load(open("data/neighborhoods.geojson"))
# sample points on ~1.2km grid inside each polygon (min 1 = representative point, max 7)
pts = {}
for f in nb["features"]:
    g = shape(f["geometry"]); name=f["properties"]["nhood"]
    minx,miny,maxx,maxy = g.bounds
    step = 0.012  # ~1.1-1.3 km
    cand = []
    y=miny+step/2
    while y<maxy:
        x=minx+step/2
        while x<maxx:
            if g.contains(Point(x,y)): cand.append((round(y,4),round(x,4)))
            x+=step
        y+=step
    if len(cand)>7:  # thin evenly
        k=len(cand)/7; cand=[cand[int(i*k)] for i in range(7)]
    if not cand:
        p=g.representative_point(); cand=[(round(p.y,4),round(p.x,4))]
    pts[name]=cand
print({k:len(v) for k,v in pts.items()})
json.dump(pts, open("data/sample_points.json","w"))

def fetch(url):
    for attempt in range(5):
        try: return json.loads(urllib.request.urlopen(url, timeout=120).read())
        except Exception as e: print("retry", e); time.sleep(4*(attempt+1))
    raise SystemExit("gave up")

# elevation (90m) for all points in one call per nbhd
elev = {}
for name,c in pts.items():
    d = fetch("https://api.open-meteo.com/v1/elevation?latitude=%s&longitude=%s" % (",".join(str(p[0]) for p in c), ",".join(str(p[1]) for p in c)))
    elev[name]=d["elevation"]; time.sleep(0.3)
json.dump(elev, open("data/elev.json","w")); print("elev done")

out = {}
for name,c in pts.items():
    acc = {"sun":[], "pm":[], "am":[], "hi":[]}
    for (lat,lon) in c:
        for yr in (2024,2025):
            d = fetch(f"https://historical-forecast-api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&start_date={yr}-06-01&end_date={yr}-09-30&hourly=sunshine_duration,cloud_cover_low,temperature_2m&models=gfs_hrrr&timezone=America/Los_Angeles")
            h=d["hourly"]; days=len(h["time"])/24
            acc["sun"].append(sum(x or 0 for x in h["sunshine_duration"])/3600/days)
            pm=[v for t,v in zip(h["time"],h["cloud_cover_low"]) if t.endswith("T14:00") and v is not None]
            am=[v for t,v in zip(h["time"],h["cloud_cover_low"]) if t.endswith("T09:00") and v is not None]
            acc["pm"].append(sum(pm)/len(pm)); acc["am"].append(sum(am)/len(am))
            tmax={}
            for t,v in zip(h["time"],h["temperature_2m"]):
                if v is None: continue
                tmax[t[:10]]=max(tmax.get(t[:10],-99),v)
            acc["hi"].append(sum(tmax.values())/len(tmax)*9/5+32)
            time.sleep(0.25)
    out[name]={k:round(sum(v)/len(v),2) for k,v in acc.items()}
    out[name]["n_points"]=len(c)
    print(name, out[name], flush=True)
json.dump(out, open("data/weather_multi.json","w"), indent=1)
print("DONE")
