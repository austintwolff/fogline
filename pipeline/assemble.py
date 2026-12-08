import json, math
from shapely.geometry import shape, Point
LAT=37.76; KX=111.32*math.cos(math.radians(LAT)); KY=110.57
nb=json.load(open("data/neighborhoods.geojson")); N={f["properties"]["nhood"]:shape(f["geometry"]).buffer(0) for f in nb["features"]}
names=sorted(N)
pop={r["geography_name"]:float(r["estimate"]) for r in json.load(open("data/pop.json"))}
geo=json.load(open("data/geo_metrics.json")); wx=json.load(open("data/weather_multi.json")); el=json.load(open("data/elev2.json"))
zori=json.load(open("data/zori_sf.json")); corr=json.load(open("data/corridors.json"))
VIOLENT={"Assault","Robbery","Homicide","Rape","Sex Offense","Weapons Offense","Weapons Carrying Etc","Weapons Offence","Human Trafficking (A), Commercial Sex Acts","Human Trafficking, Commercial Sex Acts","Human Trafficking (B), Involuntary Servitude"}
PROPERTY={"Larceny Theft","Burglary","Motor Vehicle Theft","Motor Vehicle Theft?","Malicious Mischief","Vandalism","Arson","Stolen Property"}
crime={n:{"violent":0,"property":0} for n in names}
for r in json.load(open("data/crime_nbhd_cat.json")):
    n=r.get("analysis_neighborhood"); c=r.get("incident_category"); k=int(r["n"])
    if n in crime:
        if c in VIOLENT: crime[n]["violent"]+=k
        elif c in PROPERTY: crime[n]["property"]+=k
CLEAN={"Street and Sidewalk Cleaning","Encampment","Graffiti Public","Graffiti Private","Blocked Street and Sidewalk","Litter Receptacle Maintenance"}
c311={n:{"clean":0,"noise":0} for n in names}
for r in json.load(open("data/c311_nbhd_svc.json")):
    n=r.get("analysis_neighborhood"); s=r.get("service_name"); k=int(r["n"])
    if n in c311:
        if s in CLEAN: c311[n]["clean"]+=k
        elif s=="Noise": c311[n]["noise"]+=k
WALK={"Bayview Hunters Point":(75,66,59),"Bernal Heights":(89,79,72),"Castro/Upper Market":(92,82,72),"Chinatown":(100,100,68),"Excelsior":(83,78,54),
"Financial District/South Beach":(97,99,78),"Glen Park":(83,80,67),"Golden Gate Park":(60,60,70),"Haight Ashbury":(95,74,75),"Hayes Valley":(98,89,84),
"Inner Richmond":(95,70,83),"Inner Sunset":(92,67,68),"Japantown":(99,81,83),"Lakeshore":(72,62,66),"Lincoln Park":(60,55,60),"Lone Mountain/USF":(93,72,78),
"Marina":(95,72,78),"McLaren Park":(53,65,37),"Mission":(99,91,95),"Mission Bay":(87,83,93),"Nob Hill":(99,97,68),"Noe Valley":(94,75,75),"North Beach":(97,84,71),
"Oceanview/Merced/Ingleside":(80,77,56),"Outer Mission":(89,84,56),"Outer Richmond":(86,67,70),"Pacific Heights":(97,77,73),"Portola":(72,68,55),"Potrero Hill":(90,76,80),
"Presidio":(40,54,63),"Presidio Heights":(93,67,80),"Russian Hill":(99,84,72),"Seacliff":(81,61,82),"South of Market":(97,99,94),"Sunset/Parkside":(83,60,69),
"Tenderloin":(100,100,93),"Treasure Island":(40,35,65),"Twin Peaks":(62,69,51),"Visitacion Valley":(69,66,49),"West of Twin Peaks":(74,70,57),"Western Addition":(97,81,90)}
ZIPS={"Bayview Hunters Point":[("94124",1)],"Bernal Heights":[("94110",1)],"Castro/Upper Market":[("94114",1)],"Chinatown":[("94108",1)],"Excelsior":[("94112",1)],
"Financial District/South Beach":[("94105",.5),("94111",.3),("94104",.2)],"Glen Park":[("94131",1)],"Golden Gate Park":[],"Haight Ashbury":[("94117",1)],"Hayes Valley":[("94102",1)],
"Inner Richmond":[("94118",1)],"Inner Sunset":[("94122",1)],"Japantown":[("94115",1)],"Lakeshore":[("94132",1)],"Lincoln Park":[("94121",1)],"Lone Mountain/USF":[("94118",.5),("94117",.5)],
"Marina":[("94123",1)],"McLaren Park":[("94134",1)],"Mission":[("94110",1)],"Mission Bay":[("94158",1)],"Nob Hill":[("94108",.5),("94109",.5)],"Noe Valley":[("94114",.7),("94131",.3)],
"North Beach":[("94133",1)],"Oceanview/Merced/Ingleside":[("94112",1)],"Outer Mission":[("94112",1)],"Outer Richmond":[("94121",1)],"Pacific Heights":[("94115",1)],"Portola":[("94134",1)],
"Potrero Hill":[("94107",1)],"Presidio":[("94129",1)],"Presidio Heights":[("94118",1)],"Russian Hill":[("94109",1)],"Seacliff":[("94121",1)],"South of Market":[("94103",1)],
"Sunset/Parkside":[("94122",.5),("94116",.5)],"Tenderloin":[("94102",.6),("94109",.4)],"Treasure Island":[("94130",1)],"Twin Peaks":[("94131",.6),("94114",.4)],
"Visitacion Valley":[("94134",1)],"West of Twin Peaks":[("94127",1)],"Western Addition":[("94115",.6),("94117",.4)]}
print("zips available:",sorted(zori)); missing=set(z for v in ZIPS.values() for z,_ in v)-set(zori); print("missing zips:",missing)
def rent(n):
    pairs=[(float(zori[z]["latest"][1]),w) for z,w in ZIPS[n] if z in zori]
    if not pairs: return None
    W=sum(w for _,w in pairs); return round(sum(v*w for v,w in pairs)/W)
def rent_yoy(n):
    pairs=[((float(zori[z]["latest"][1])/float(zori[z]["yr_ago"][1])-1)*100,w) for z,w in ZIPS[n] if z in zori and zori[z]["yr_ago"]]
    if not pairs: return None
    W=sum(w for _,w in pairs); return round(sum(v*w for v,w in pairs)/W,1)
cpts=[Point(c["lon"],c["lat"]) for c in corr]
rows=[]
for n in names:
    g=N[n]; p=pop.get(n,0); a=geo[n]["area_km2"]
    cen=g.representative_point()
    dmin=min(((g.distance(pt))*100 for pt in cpts))  # degrees -> rough km (1 deg ~ 100km avg) ; refine below
    dists=[]
    for pt in cpts:
        d=g.distance(pt)
        # anisotropic approx: use nearest boundary point not computed; scale deg by avg km/deg
        dists.append(d*((KX+KY)/2))
    near=sum(1 for d in dists if d<=1.0)
    rows.append({"name":n,"pop":int(p),"area_km2":a,"residential":p>=1500,
      "sun_hrs":wx[n]["sun"],"pm_lowcloud":wx[n]["pm"],"am_lowcloud":wx[n]["am"],"summer_high_f":wx[n]["hi"],
      "violent_per_1k":round(crime[n]["violent"]/p*1000,1) if p>0 else None,"property_per_1k":round(crime[n]["property"]/p*1000,1) if p>0 else None,
      "violent_n":crime[n]["violent"],"property_n":crime[n]["property"],
      "clean_per_km2":round(c311[n]["clean"]/a,0),"noise_per_km2":round(c311[n]["noise"]/a,0),
      "walk":WALK[n][0],"transit":WALK[n][1],"bike":WALK[n][2],
      "rent":rent(n),"rent_yoy":rent_yoy(n),
      "park_400m_pct":geo[n]["park_400m_pct"],"park_share_pct":geo[n]["park_share_pct"],
      "food":geo[n]["food"],"food_per_km2":round(geo[n]["food"]/a,1),"grocery":geo[n]["grocery"],"gym":geo[n]["gym"],
      "hill_step_m":el[n]["mean_step_m"],"elev_mean_m":el[n]["mean_m"],
      "corridor_km":round(min(dists),2),"corridors_1km":near,
      "lat":round(cen.y,4),"lon":round(cen.x,4)})
json.dump({"nbhd":rows,"corridors":corr},open("data/metrics.json","w"),indent=1)
import statistics
for k in ["sun_hrs","violent_per_1k","property_per_1k","clean_per_km2","walk","rent","park_400m_pct","food_per_km2","hill_step_m","corridor_km"]:
    v=[r[k] for r in rows if r[k] is not None and r["residential"]]; print(k,min(v),round(statistics.median(v),1),max(v))
for r in rows: print(r["name"],r["pop"],r["sun_hrs"],r["violent_per_1k"],r["rent"],r["park_400m_pct"],r["food"],r["corridor_km"])
