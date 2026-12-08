import json, urllib.request, urllib.parse, re, sys
exec(open("corridors.py").read().split("bb=")[0])  # reuse C list
bb="37.70,-122.52,37.83,-122.35"
blocks=[]
for label,nb,a,b,desc in C:
    blocks.append(f'way["name"="{a}"]({bb})->.a;way["name"="{b}"]({bb})->.b;node(w.a)(w.b);out;out count;')
q="[out:json][timeout:170];"+"".join(blocks)
data=urllib.parse.urlencode({"data":q}).encode()
for host in ["https://overpass-api.de/api/interpreter","https://overpass.kumi.systems/api/interpreter"]:
    try:
        req=urllib.request.Request(host,data=data,headers={"User-Agent":"sf-livability-research/0.1"})
        els=json.loads(urllib.request.urlopen(req,timeout=200).read())["elements"]; print("host ok",host,len(els)); break
    except Exception as e: print("fail",host,e); els=None
if els is None: sys.exit(1)
out=[]; i=0; buf=[]
for el in els:
    if el["type"]=="count":
        label,nb,a,b,desc=C[i]
        if buf:
            lat=sum(e["lat"] for e in buf)/len(buf); lon=sum(e["lon"] for e in buf)/len(buf)
            out.append({"label":label,"nbhd":nb,"lat":round(lat,5),"lon":round(lon,5),"desc":desc}); print("ok",label,round(lat,4),round(lon,4),len(buf))
        else: print("MISS",label)
        i+=1; buf=[]
    else: buf.append(el)
json.dump(out,open("data/corridors.json","w"),indent=1); print("saved",len(out))
