import json, urllib.request, urllib.parse
def op(q):
    data = urllib.parse.urlencode({"data": q}).encode()
    req = urllib.request.Request("https://overpass.kumi.systems/api/interpreter", data=data, headers={"User-Agent":"sf-livability-research/0.1"})
    return urllib.request.urlopen(req, timeout=300).read()
bb = "37.700,-122.525,37.835,-122.350"
q1 = f"""[out:json][timeout:180];
( node["amenity"~"^(cafe|restaurant|bar|pub)$"]({bb});
  node["shop"~"^(supermarket|greengrocer|bakery)$"]({bb});
  node["leisure"="fitness_centre"]({bb});
  way["amenity"~"^(cafe|restaurant|bar|pub)$"]({bb});
  way["shop"~"^(supermarket|greengrocer|bakery)$"]({bb});
); out center tags;"""
b = op(q1); open("data/amenities.json","wb").write(b); print("amenities", len(json.loads(b)["elements"]))
q2 = f"""[out:json][timeout:180];
( way["highway"~"^(motorway|trunk|primary|secondary)$"]({bb}); ); out geom;"""
b = op(q2); open("data/roads.json","wb").write(b); print("roads", len(json.loads(b)["elements"]), len(b))
q3 = f"""[out:json][timeout:180];
( way["leisure"~"^(park|garden|nature_reserve|dog_park|playground)$"]({bb});
  way["natural"="beach"]({bb});
  relation["leisure"~"^(park|nature_reserve)$"]({bb});
  relation["boundary"="protected_area"]({bb});
); out geom;"""
b = op(q3); open("data/osm_parks.json","wb").write(b); print("parks", len(json.loads(b)["elements"]), len(b))
