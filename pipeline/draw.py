import json, math, os, time
from shapely.geometry import shape, Polygon, MultiPolygon, LineString, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
t0=time.time()
def rnd(coords): return [[round(x,4),round(y,4)] for x,y in coords]
nb=json.load(open("data/neighborhoods.geojson")); N={f["properties"]["nhood"]:shape(f["geometry"]).buffer(0) for f in nb["features"]}
land=unary_union(list(N.values())); landB=land.buffer(0.001).simplify(0.0005)
def km2(g): return g.area*111.32*math.cos(math.radians(37.76))*110.57
parks=[]
for f in json.load(open("data/parks.geojson"))["features"]:
    if f["geometry"]: parks.append(shape(f["geometry"]).buffer(0))
for el in json.load(open("data/osm_parks.json"))["elements"]:
    if el["type"]=="way" and "geometry" in el:
        c=[(p["lon"],p["lat"]) for p in el["geometry"]]
        if len(c)>=4 and c[0]==c[-1]:
            p=Polygon(c).buffer(0)
            if not p.is_empty: parks.append(p)
    elif el["type"]=="relation":
        for m in el.get("members",[]):
            if m.get("role")=="outer" and "geometry" in m:
                c=[(p["lon"],p["lat"]) for p in m["geometry"]]
                if len(c)>=4 and c[0]==c[-1]:
                    try:
                        p=Polygon(c).buffer(0)
                        if not p.is_empty: parks.append(p)
                    except Exception: pass
for pn in ["Golden Gate Park","Presidio","McLaren Park","Lincoln Park"]: parks.append(N[pn])
big=[p.simplify(0.0001) for p in parks if km2(p)>=0.004]
parkU=unary_union(big).intersection(landB)
print("parks",len(big),round(km2(parkU),1),"t",round(time.time()-t0,1))
def poly_coords(g):
    polys=[g] if isinstance(g,Polygon) else [p for p in g.geoms if isinstance(p,Polygon)]
    return [[rnd(p.exterior.coords)]+[rnd(r.coords) for r in p.interiors] for p in polys if not p.is_empty]
draw={"nbhd":[{"name":n,"rings":poly_coords(g.simplify(0.00015,preserve_topology=True))} for n,g in N.items()],
      "parks":poly_coords(parkU.simplify(0.00025,preserve_topology=True)),
      "land":poly_coords(land.simplify(0.0002,preserve_topology=True))}
roads=json.load(open("data/roads.json")); lines={"major":[],"secondary":[]}
for el in roads["elements"]:
    if "geometry" not in el: continue
    hw=el["tags"].get("highway"); c=[(p["lon"],p["lat"]) for p in el["geometry"]]
    if len(c)<2: continue
    ls=LineString(c)
    if not ls.intersects(landB): continue
    ls=ls.simplify(0.00025)
    (lines["major"] if hw in ("motorway","trunk","primary") else lines["secondary"]).append(rnd(ls.coords))
draw["roads"]=lines
json.dump(draw,open("data/draw.json","w"),separators=(",",":"))
print("draw.json bytes",os.path.getsize("data/draw.json"),"roads",len(lines["major"]),len(lines["secondary"]),"t",round(time.time()-t0,1))
