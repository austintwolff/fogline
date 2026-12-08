"""Build index.html: one self-contained page with all data embedded.
Needs: pip install shapely.  Run from the repo root: python build.py"""
import json, csv, math, collections
SNAPSHOT="Oct 14, 2026"   # date the public data was pulled; the page is a static snapshot
SITE="https://austintwolff.github.io/fogline/"
from shapely.geometry import shape, Point
draw=json.load(open("data/draw.json")); metrics=json.load(open("data/metrics.json"))
places=json.load(open("data/crowd_places.json"))
rows=list(csv.DictReader(open("crowd/mentions_raw.tsv"),delimiter="\t"))
# buzz per neighborhood
buzz={}
by=collections.defaultdict(list)
for r in rows: by[r["nbhd"]].append(r)
for n,rs in by.items():
    pos=sum(1 for r in rs if r["sentiment"]=="+"); neg=sum(1 for r in rs if r["sentiment"]=="-"); mixed=sum(1 for r in rs if r["sentiment"]=="~")
    share=(pos+1)/(pos+neg+2)*100
    order={"+":0,"~":1,"-":2}
    qs=sorted(rs,key=lambda r:order[r["sentiment"]])
    buzz[n]={"pos":pos,"neg":neg,"mixed":mixed,"n":len(rs),"share":round(share,1) if len(rs)>=3 else None,
             "quotes":[{"q":r["quote"][:220],"s":r["sentiment"],"src":r["source"][:90]} for r in qs[:8]]}
# crowd gravity per neighborhood
nb=json.load(open("data/neighborhoods.geojson")); N={f["properties"]["nhood"]:shape(f["geometry"]).buffer(0) for f in nb["features"]}
KX=111.32*math.cos(math.radians(37.76)); KY=110.57
def dist_km(g,lat,lon):
    p=Point(lon,lat)
    if g.contains(p): return 0.0
    q=g.exterior if g.geom_type=="Polygon" else max(g.geoms,key=lambda x:x.area).exterior
    # nearest point via shapely (degrees) then scale
    from shapely.ops import nearest_points
    a,b=nearest_points(g,p); return math.hypot((a.x-b.x)*KX,(a.y-b.y)*KY)
raw={}
for n,g in N.items():
    raw[n]=sum(c["w"]*math.exp(-dist_km(g,c["lat"],c["lon"])/0.7) for c in places if c["kind"]=="love")
mx=max(raw.values())
extra=json.load(open("data/extra_geo.json")); trees=json.load(open("data/trees.json")); tdt=json.load(open("data/transit_downtown.json"))
cb={r.get("analysis_neighborhood"):int(r["n"]) for r in json.load(open("data/carbreakins.json"))}
ca={r.get("analysis_neighborhood"):r for r in json.load(open("data/crashes_all.json"))}
cp={r.get("analysis_neighborhood"):int(r["n"]) for r in json.load(open("data/crashes_ped.json"))}
YRS=3.8  # 2023-01 .. 2026-10
for r in metrics["nbhd"]:
    r["crowd_near"]=round(raw[r["name"]]/mx*100,1)
    b=buzz.get(r["name"]); r["buzz"]=b["share"] if b else None
    r["buzz_n"]=b["n"] if b else 0
    n=r["name"]; a=r["area_km2"]
    r["carbreak_per_km2"]=round(cb.get(n,0)/a,0)
    r["injury_per_km2"]=round(int(ca[n]["inj"])/YRS/a,1) if n in ca else 0
    r["ped_crashes"]=round(cp.get(n,0)/YRS,1)
    r["rail_800m_pct"]=extra[n]["rail_800m_pct"]; r["bars"]=extra[n]["bars"]; r["bars_per_km2"]=round(extra[n]["bars"]/a,1); r["dog_parks"]=extra[n]["dog_parks"]
    r["trees_per_km2"]=round(trees[n]/a,0)
    r["transit_min"]=tdt.get(n)
data={"draw":draw,"metrics":metrics,"crowd":{"places":places,"buzz":buzz,"n_mentions":len(rows)},"built":SNAPSHOT}
html=open("template.html").read().replace("__DATA__", json.dumps(data,separators=(",",":")))
import re
def esc_html(t): return "".join(ch if ord(ch)<128 else "&#%d;"%ord(ch) for ch in t)
def esc_js(t): return "".join(ch if ord(ch)<128 else "".join("\\u%04x"%u for u in (ch.encode("utf-16-be")[i:i+2] for i in range(0,len(ch.encode("utf-16-be")),2)) and [int.from_bytes(ch.encode("utf-16-be")[i:i+2],"big") for i in range(0,len(ch.encode("utf-16-be")),2)]) for ch in t)
parts=re.split(r'(<script[^>]*>.*?</script>)', html, flags=re.S)
html="".join(esc_js(p) if p.startswith("<script") else esc_html(p) for p in parts)
assert all(ord(c)<128 for c in html), "non-ascii left"
HEAD=f'''<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Compare San Francisco neighborhoods on sunshine, safety, transit, rent, parks and street life. Set what matters with sliders and the map re-ranks. Public-data snapshot, {SNAPSHOT}.">
<meta property="og:title" content="Fogline">
<meta property="og:description" content="A slider-driven map for comparing San Francisco neighborhoods, built on public data.">
<meta property="og:image" content="{SITE}assets/screenshot.png">
<link rel="icon" type="image/png" href="assets/icon.png">
<style>[hidden]{{display:none!important}}</style>
'''
open("index.html","w").write(HEAD+html)
import os; print("index.html", os.path.getsize("index.html"), "places", len(places))
for r in sorted(metrics["nbhd"],key=lambda r:-r["crowd_near"])[:12]: print(r["name"], r["crowd_near"], r["buzz"], r["buzz_n"])
