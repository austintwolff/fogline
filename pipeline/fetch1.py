import json, urllib.request, urllib.parse, csv, time, sys
from shapely.geometry import shape
def get(url, headers=None):
    req = urllib.request.Request(url, headers=headers or {"User-Agent":"sf-livability-research/0.1"})
    return urllib.request.urlopen(req, timeout=120).read()
def soda(ds, params):
    return json.loads(get("https://data.sfgov.org/resource/%s.json?%s" % (ds, urllib.parse.urlencode(params))))

# --- crime by neighborhood x category, last 12 months
crime = soda("wg3w-h783", {"$select":"analysis_neighborhood,incident_category,count(*) as n","$group":"analysis_neighborhood,incident_category","$where":"incident_date > '2025-10-01T00:00:00'","$limit":5000})
json.dump(crime, open("data/crime_nbhd_cat.json","w"))
print("crime rows", len(crime))
# --- 311 by neighborhood x service, last 12 months
c311 = soda("vw6y-z8j6", {"$select":"analysis_neighborhood,service_name,count(*) as n","$group":"analysis_neighborhood,service_name","$where":"requested_datetime > '2025-10-01T00:00:00'","$limit":5000})
json.dump(c311, open("data/c311_nbhd_svc.json","w"))
print("311 rows", len(c311))
# --- population
pop = soda("4qbq-hvtt", {"$select":"geography_name,estimate","$where":"geography='neighborhood' AND demographic_category='all' AND end_year='2023'","$limit":100})
json.dump(pop, open("data/pop.json","w")); print("pop", len(pop))

# --- ZIP polygons attempts
for u in ["https://data.sfgov.org/resource/srq6-hmpi.geojson?$select=*&$limit=100",
          "https://data.sfgov.org/api/geospatial/srq6-hmpi?method=export&format=GeoJSON",
          "https://data.sfgov.org/resource/u5j3-svi6.geojson?$limit=200"]:
    try:
        b = get(u); d = json.loads(b)
        print("ZIP", u[:60], len(d["features"]), d["features"][0]["properties"])
        if d["features"][0]["properties"]:
            open("data/zips.geojson","wb").write(b); break
    except Exception as e: print("ZIP fail", u[:60], e)

# --- Zillow ZIP rents (latest month) for SF
rows = list(csv.reader(open("data/zori_zip.csv")))
hdr = rows[0]; months = hdr[9:]
zori = {}
for r in rows[1:]:
    if r[6]=="San Francisco" and r[5]=="CA":
        vals = [(m,v) for m,v in zip(months, r[9:]) if v]
        if vals: zori[r[2]] = {"latest": vals[-1], "yr_ago": vals[-13] if len(vals)>13 else None}
json.dump(zori, open("data/zori_sf.json","w")); print("zori zips", len(zori), list(zori.items())[:3])

# --- centroids for Open-Meteo
nb = json.load(open("data/neighborhoods.geojson"))
cents = {}
for f in nb["features"]:
    g = shape(f["geometry"]); p = g.representative_point()
    cents[f["properties"]["nhood"]] = (round(p.y,4), round(p.x,4), g.area)
json.dump(cents, open("data/centroids.json","w"))
print("centroids", len(cents))
