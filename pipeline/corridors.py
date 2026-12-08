import json, urllib.request, urllib.parse, time
C = [
 ("Valencia St & 18th St","Mission","Valencia Street","18th Street","Restaurants, bars, bookstores; Dolores Park two blocks away. The default 'cool street' answer."),
 ("Mission St & 24th St","Mission","Mission Street","24th Street","Latino cultural corridor: taquerias, murals, bakeries, 24th St BART."),
 ("Clement St & 6th Ave","Inner Richmond","Clement Street","6th Avenue","'Second Chinatown': dim sum, Burmese, Green Apple Books, cheap great food."),
 ("Chestnut St & Fillmore St","Marina","Chestnut Street","Fillmore Street","Brunch, fitness studios, bars; young-professional nightlife hub."),
 ("Divisadero St & Grove St","Western Addition","Divisadero Street","Grove Street","NoPa: restaurants, bars, Alamo Square around the corner."),
 ("Hayes St & Octavia Blvd","Hayes Valley","Hayes Street","Octavia Boulevard","Boutiques, wine bars, Patricia's Green; walkable to Civic Center and the Opera."),
 ("Fillmore St & Clay St","Pacific Heights","Fillmore Street","Clay Street","Upper Fillmore: upscale shops, cafes, quiet tree-lined blocks."),
 ("Polk St & Green St","Russian Hill","Polk Street","Green Street","Polk Gulch / Russian Hill: neighborhood bars, bakeries, Swensen's."),
 ("Union St & Laguna St","Marina","Union Street","Laguna Street","Cow Hollow: boutiques, brunch spots, sunny side streets."),
 ("24th St & Castro St","Noe Valley","24th Street","Castro Street","Noe Valley main street: cafes, stroller-friendly, Saturday farmers market."),
 ("Castro St & 18th St","Castro/Upper Market","Castro Street","18th Street","Castro: nightlife, Castro Theatre, sunny and lively."),
 ("Columbus Ave & Grant Ave","North Beach","Columbus Avenue","Grant Avenue","North Beach: Italian cafes, City Lights, Washington Square."),
 ("Haight St & Masonic Ave","Haight Ashbury","Haight Street","Masonic Avenue","Upper Haight: vintage, record stores, Golden Gate Park at the end of the street."),
 ("Cortland Ave & Bocana St","Bernal Heights","Cortland Avenue","Bocana Street","Bernal village: small-town feel, sunny, Bernal Hill views."),
 ("18th St & Connecticut St","Potrero Hill","18th Street","Connecticut Street","Potrero Hill village: sunny, quiet, great coffee and views."),
 ("Irving St & 9th Ave","Inner Sunset","Irving Street","9th Avenue","Inner Sunset: dense food scene next to Golden Gate Park and UCSF."),
 ("Judah St & 46th Ave","Sunset/Parkside","Judah Street","46th Avenue","Outer Sunset: surf-town vibe, Ocean Beach, cafes along Judah."),
 ("West Portal Ave & Vicente St","West of Twin Peaks","West Portal Avenue","Vicente Street","West Portal: old-school main street, Muni to downtown in minutes."),
 ("Cole St & Carl St","Haight Ashbury","Cole Street","Carl Street","Cole Valley: quiet village corner, N-Judah, Tank Hill views."),
 ("Balboa St & 38th Ave","Outer Richmond","Balboa Street","38th Avenue","Balboa Village: Balboa Theatre, cafes, a short walk to the ocean."),
 ("Church St & Market St","Castro/Upper Market","Church Street","Market Street","Duboce Triangle hub: transit, Duboce Park, cafes."),
 ("3rd St & 22nd St","Potrero Hill","3rd Street","22nd Street","Dogpatch: breweries, galleries, waterfront parks, new builds."),
 ("Diamond St & Chenery St","Glen Park","Diamond Street","Chenery Street","Glen Park village: tiny downtown, BART, canyon trails."),
 ("Post St & Buchanan St","Japantown","Post Street","Buchanan Street","Japantown: Peace Plaza, ramen, Kinokuniya."),
 ("Embarcadero & Market St","Financial District/South Beach","The Embarcadero","Market Street","Ferry Building: farmers market, bay views, Ferry to Marin/Oakland."),
 ("Grant Ave & Clay St","Chinatown","Grant Avenue","Clay Street","Chinatown core: dim sum, Portsmouth Square, dense and historic."),
]
bb="37.70,-122.52,37.83,-122.35"
def op(q):
    data=urllib.parse.urlencode({"data":q}).encode()
    req=urllib.request.Request("https://overpass.kumi.systems/api/interpreter",data=data,headers={"User-Agent":"sf-livability-research/0.1"})
    return json.loads(urllib.request.urlopen(req,timeout=120).read())
out=[]
for label,nb,a,b,desc in C:
    q=f'[out:json][timeout:60];way["name"="{a}"]({bb})->.a;way["name"="{b}"]({bb})->.b;node(w.a)(w.b);out;'
    try:
        els=op(q)["elements"]
        if els:
            lat=sum(e["lat"] for e in els)/len(els); lon=sum(e["lon"] for e in els)/len(els)
            out.append({"label":label,"nbhd":nb,"lat":round(lat,5),"lon":round(lon,5),"desc":desc}); print("ok",label,round(lat,4),round(lon,4),len(els))
        else: print("MISS",label)
    except Exception as e: print("ERR",label,e)
    time.sleep(1)
json.dump(out,open("data/corridors.json","w"),indent=1)
