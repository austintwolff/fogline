import json, urllib.request, urllib.parse, sys
# label, nbhd, streetA, streetB, kind (love|watch), weight (threads naming it), short excerpt, source
P = [
 ('Green St between Grant & Stockton', 'North Beach', 'Green Street', 'Grant Avenue', 'love', 3, 'Top answer: Green between Grant and Stockton in North Beach', 'r/sanfrancisco favorite street blocks'),
 ('Columbus Ave & Grant Ave', 'North Beach', 'Columbus Avenue', 'Grant Avenue', 'love', 6, "North Beach: amazing balance of nightlife, shopping, restaurants, density; 'Hell yeah it's worth it. Give up...", 'r/AskSF Is moving to North Beach worth it'),
 ('Columbus Ave & Broadway', 'North Beach', 'Columbus Avenue', 'Broadway', 'love', 2, 'Most bars and foot traffic: Columbus & Broadway', 'r/sanfrancisco intersections with most bars'),
 ('Filbert Steps (Telegraph Hill)', 'North Beach', 'Filbert Street', 'Montgomery Street', 'love', 3, 'Telegraph Hill: base of Coit Tower, super quiet up the hill, little streets with very little...', 'r/AskSF Moving to sf looking for quiet'),
 ('Hyde St & Union St', 'Russian Hill', 'Hyde Street', 'Union Street', 'love', 3, 'Telegraph Hill / North Beach, Russian Hill, Hyde Street in Nob Hill are most picturesque and...', 'r/sanfrancisco couple in their 20s'),
 ('Polk St & Green St', 'Russian Hill', 'Polk Street', 'Green Street', 'love', 5, 'Polk in Russian Hill is still very much alive; great walkability, dining and nightlife, generally safe', 'r/sanfrancisco, r/SFBayHousing'),
 ('Polk St & Broadway', 'Russian Hill', 'Polk Street', 'Broadway', 'love', 2, 'Lots of sunshine and life (but also noise). Great walkability, great dining and nightlife', 'r/SFBayHousing Polk and Broadway'),
 ('Polk St & Sacramento St', 'Nob Hill', 'Polk Street', 'Sacramento Street', 'love', 2, 'Fun area to walk around, great restaurants, central to downtown. Really enjoyed living there', 'r/AskSF Polk and Sacramento'),
 ('Macondray Lane', 'Russian Hill', 'Macondray Lane', 'Taylor Street', 'love', 1, 'Macondray is serene', 'r/AskSF cute quiet alleyways'),
 ('Hayes St & Octavia Blvd', 'Hayes Valley', 'Hayes Street', 'Octavia Boulevard', 'love', 9, 'Hayes Street through Hayes Valley is very quaint, then Alamo Square, the Panhandle, Golden Gate Park...', 'r/AskSF favorite street; r/sanfrancisco singles in 30s'),
 ('Hayes St & Gough St', 'Hayes Valley', 'Hayes Street', 'Gough Street', 'love', 2, 'Most bars and foot traffic: Hayes/Gough', 'r/sanfrancisco intersections with most bars'),
 ('Haight St & Fillmore St (Lower Haight)', 'Hayes Valley', 'Haight Street', 'Fillmore Street', 'love', 6, 'Lower Haight is easily the best neighborhood in the city. Lower-key grungy feel, dive bars between...', 'r/sanfrancisco Lower Haight; r/AskSF 34F recs'),
 ('Church St & Market St (Duboce Triangle)', 'Castro/Upper Market', 'Church Street', 'Market Street', 'love', 6, 'Duboce is quiet but pretty and really its own unique place; Duboce Park is a great...', 'r/AskSF Hayes Valley / Lower Haight / Duboce'),
 ('Duboce Park', 'Castro/Upper Market', 'Duboce Avenue', 'Scott Street', 'love', 2, 'Duboce Park: good balance of city and residential quaintness', 'r/sanfrancisco Residents of SF favorite neighborhood'),
 ('Castro St & 18th St', 'Castro/Upper Market', 'Castro Street', '18th Street', 'love', 6, 'The Castro is sunny; clean, polite enough, and boozy; easy commute to FiDi; side streets quiet...', 'r/AskSF, r/sanfrancisco'),
 ('Saturn St & Vulcan Stairway', 'Castro/Upper Market', 'Saturn Street', 'Ord Street', 'love', 2, 'Saturn st and Vulcan stairway. I often see our wild parrot friends there', 'r/AskSF cute quiet alleyways'),
 ('Divisadero St & Grove St (NoPa)', 'Western Addition', 'Divisadero Street', 'Grove Street', 'love', 8, "I love the Divisadero corridor/NoPa/Alamo Square: central, easy to get around, great walkability. 'Lived here several...", 'r/sanfrancisco, r/AskSF, r/SFbitcheswithtaste'),
 ('Page St & Divisadero St', 'Western Addition', 'Page Street', 'Divisadero Street', 'love', 2, 'Page bar at Page and Divis: live music and good vibes; summer pop-ups', 'r/AskSF favorite street'),
 ('Haight St & Pierce St', 'Western Addition', 'Haight Street', 'Pierce Street', 'love', 1, "Lived at Haight and Pierce for 17 years and can't imagine living anywhere else", 'r/sanfrancisco Haight @ Divisadero'),
 ('Alamo Square', 'Western Addition', 'Hayes Street', 'Steiner Street', 'love', 3, 'Alamo Square: good views, close to the park; walkable to Painted Ladies', 'r/AskSF best neighborhood to live'),
 ('Panhandle', 'Western Addition', 'Fell Street', 'Ashbury Street', 'love', 2, 'Panhandle has to be miles better for dogs; NoPa near the Panhandle', 'r/AskSF Mission or Panhandle for dogs'),
 ('Haight St & Masonic Ave', 'Haight Ashbury', 'Haight Street', 'Masonic Avenue', 'love', 3, 'Underrated: Upper Haight; incredibly walkable, bikeable, close to transit and some nightlife. (Some say Haight St...', 'r/AskSF new grad safe areas; r/AskSF NOPA polk gulch Haight'),
 ('Carl St & Cole St (Cole Valley)', 'Haight Ashbury', 'Carl Street', 'Cole Street', 'love', 10, 'Cole Valley is a gem of a neighborhood. Quiet, safe, village strip a few blocks long...', 'r/AskSF, r/SFbitcheswithtaste, Quora'),
 ('Stanyan St & Beulah St (Kezar)', 'Haight Ashbury', 'Stanyan Street', 'Beulah Street', 'love', 1, 'Cole Valley condo near Stanyan & Beulah: you will likely love living there', 'r/AskSF Cole Valley Condo'),
 ('Fillmore St & Clay St', 'Pacific Heights', 'Fillmore Street', 'Clay Street', 'love', 6, 'Walk Fillmore Street from Geary to Broadway; Pac Heights is lively between Fillmore and Union; quiet...', 'r/AskSF Pac heights info; pros and cons of Pac Heights'),
 ('Union St & Laguna St (Cow Hollow)', 'Marina', 'Union Street', 'Laguna Street', 'love', 4, 'Most bars and foot traffic: Union/Webster; check out Union/Cow Hollow', 'r/sanfrancisco; r/AskSF 2025 recs'),
 ('Chestnut St & Fillmore St', 'Marina', 'Chestnut Street', 'Fillmore Street', 'love', 6, 'Marina: food is excellent, bars are great, people always in a good mood; super clean and...', 'r/sanfrancisco Marina threads; r/AskSF 22yo'),
 ('Post St & Buchanan St (Japantown)', 'Japantown', 'Post Street', 'Buchanan Street', 'love', 2, 'Japantown is right there; walkable to Fillmore and Polk', 'r/AskSF Pac heights info'),
 ('Clement St & 6th Ave', 'Inner Richmond', 'Clement Street', '6th Avenue', 'love', 10, "Best street: Clement for wonderful, somewhat affordable restaurants and bars. 'I flipping LOVE the Inner Richmond...", 'r/sanfrancisco best and worst streets; r/AskSF Richmond threads'),
 ('Arguello Blvd & Clement St', 'Inner Richmond', 'Arguello Boulevard', 'Clement Street', 'love', 2, 'I love Arguello! Perfect entrance to Golden Gate Park and the Presidio. Arsicault, Arguello Market, Velo...', 'r/AskSF favorite street'),
 ('Lake St & 8th Ave', 'Inner Richmond', 'Lake Street', '8th Avenue', 'love', 2, 'Top answer: Lake is one of my favorite streets', 'r/AskSF most beautiful streets'),
 ('Balboa St & 38th Ave', 'Outer Richmond', 'Balboa Street', '38th Avenue', 'love', 5, 'Outer Richmond: 2 minutes from the beach, 1 from Sutro Park, 3 from Golden Gate Park...', 'r/sanfrancisco favorite neighborhood (top answer twice); r/AskSF'),
 ('20th Ave & Fulton St', 'Outer Richmond', '20th Avenue', 'Fulton Street', 'love', 1, 'Used to live on 20th and Fulton, very very safe area (families, elderly, residential)', 'r/sanfrancisco which neighborhood is safer'),
 ('El Camino Del Mar (Sea Cliff)', 'Seacliff', 'El Camino Del Mar', '32nd Avenue', 'love', 1, "I'll start with the lovely El Camino Del Mar", 'r/AskSF SF native streets'),
 ('Lands End', 'Lincoln Park', 'Point Lobos Avenue', 'El Camino Del Mar', 'love', 2, 'Where to go to romanticize the city: Lands End', 'r/sanfrancisco (181 answers, top answer)'),
 ('9th Ave & Irving St', 'Inner Sunset', '9th Avenue', 'Irving Street', 'love', 10, "9th and Irving always has a good vibe and is right next to GGP. 'Inner Sunset...", 'r/sanfrancisco favorite intersection; r/AskSF Inner Sunset threads'),
 ('20th Ave & Irving St', 'Inner Sunset', '20th Avenue', 'Irving Street', 'love', 2, '20th and Irving: good spot for neighborhood shopping and a lot of my favorite food places...', 'r/AskSF; r/sanfrancisco Irving cooler than Clement'),
 ('Judah St & 46th Ave', 'Sunset/Parkside', 'Judah Street', '46th Avenue', 'love', 5, "Outer Sunset: scenic and quiet, families and surfers; cool spots around Noriega, Judah and Irving; 'Sunset...", 'r/sanfrancisco Judah St; r/bayarea'),
 ('Noriega St & 45th Ave', 'Sunset/Parkside', 'Noriega Street', '45th Avenue', 'love', 2, 'The cool spots in Outer Sunset are located around blocks of Noriega, Judah and Irving', 'r/sanfrancisco Outer Sunset'),
 ('42nd Ave & Irving St', 'Sunset/Parkside', '42nd Avenue', 'Irving Street', 'love', 1, '42nd and Irving: old school, park, and beach within sight', "r/sanfrancisco readers' choice beautiful streets"),
 ('Stern Grove', 'Sunset/Parkside', '19th Avenue', 'Sloat Boulevard', 'love', 1, 'Stern Grove is the best dog park in the city, off leash and enclosed', 'r/AskSF dog friendly neighborhoods'),
 ('West Portal Ave & Vicente St', 'West of Twin Peaks', 'West Portal Avenue', 'Vicente Street', 'love', 6, 'I love West Portal. Very small-town feel in an already small town. Served by many streetcar...', 'r/AskSF, r/sanfrancisco West Portal threads'),
 ('Diamond St & Chenery St (Glen Park)', 'Glen Park', 'Diamond Street', 'Chenery Street', 'love', 9, 'Born and raised in the city, by far my favorite neighborhood is Glen Park. Village-like identity...', 'r/sanfrancisco most underrated (top answer); r/AskSF'),
 ('24th St & Castro St (Noe Valley)', 'Noe Valley', '24th Street', 'Castro Street', 'love', 9, "Noe Valley: very walkable, quiet, safe, gyms, Whole Foods; sunny, quaint; 'the only neighborhood I'd raise...", 'r/AskSF quiet+safe; r/AskSF young family; Blind'),
 ('Sanchez Slow Street', 'Noe Valley', 'Sanchez Street', '24th Street', 'love', 1, 'Gorgeous slow Sanchez St; beautiful Victorian-lined streets', 'r/BayAreaRealEstate LOVE Noe Valley'),
 ('Fair Oaks St', 'Mission', 'Fair Oaks Street', '23rd Street', 'love', 1, 'Fair Oaks in Mission/Noe Valley: a beautiful mini historic district', 'r/AskSF SF native streets'),
 ('Valencia St & 18th St', 'Mission', 'Valencia Street', '18th Street', 'love', 9, "Valencia is the restaurant/bar street, roughly 16th to 24th; 'I always love walking from the Castro...", 'r/AskSF cool areas to browse; r/sanfrancisco'),
 ('Dolores Park (Dolores & 19th)', 'Mission', 'Dolores Street', '19th Street', 'love', 4, 'Sunny days in Dolores Park are some of the happiest moments in life; the Dolores Park...', 'Quora; r/sanfrancisco intersections'),
 ('Valencia St & 24th St', 'Mission', 'Valencia Street', '24th Street', 'love', 3, "Live south of 18th St; 24th/Valencia studio 'will not pay off to wait'; Cesar Chavez &...", 'r/AskSF Mission threads'),
 ('Mission St & 24th St', 'Mission', 'Mission Street', '24th Street', 'love', 2, "Don't avoid the Mission; it is the cultural heartbeat of San Francisco", 'r/AskSF unsafe areas to avoid (top answer)'),
 ('16th St between Mission & Valencia', 'Mission', '16th Street', 'Valencia Street', 'love', 1, 'I met my husband jaywalking on 16th st between Mission and Valencia', 'r/sanfrancisco Intersections'),
 ('Cortland Ave & Bocana St (Bernal)', 'Bernal Heights', 'Cortland Avenue', 'Bocana Street', 'love', 7, "Cortland is a cute little Main Street; Bernal is rad and tourists never go there; 'Bernal...", 'r/AskSF, r/SFbitcheswithtaste, r/SanFranciscoSecrets'),
 ('18th St & Connecticut St (Potrero Hill)', 'Potrero Hill', '18th Street', 'Connecticut Street', 'love', 8, "'Potrero Hill or die' people; residential vibes, one of the warmer and sunnier neighborhoods; amazing downtown...", 'r/sanfrancisco ride-or-die; r/AskSF Tell me about Potrero Hill'),
 ('3rd St & 22nd St (Dogpatch)', 'Potrero Hill', '3rd Street', '22nd Street', 'love', 8, 'Dogpatch: great views, easy parking, feels safe, close to Caltrain and freeways; flat so you can...', 'r/AskSF, r/sanfrancisco Dogpatch threads; Blind'),
 ('Crane Cove Park', 'Potrero Hill', '19th Street', 'Illinois Street', 'love', 1, 'Crane Cove park, a few dog parks, DogPile boarding; perfect neighborhood for us', 'r/AskSF golden retriever'),
 ('South Park', 'Financial District/South Beach', 'South Park', '2nd Street', 'love', 1, 'South Park: easy to overlook, right next to SoMa and downtown', 'r/sanfrancisco most underrated'),
 ('Ferry Building / Embarcadero', 'Financial District/South Beach', 'The Embarcadero', 'Market Street', 'love', 3, 'Embarcadero at night: great view of the Bay Bridge lit up; amazing sunset views from Rincon...', 'r/sanfrancisco favorite street to walk'),
 ('Folsom St & 8th St', 'South of Market', 'Folsom Street', '8th Street', 'love', 1, "Mine is Folsom and 8th: F8, Cat Club, El Capitan, Anton's Pizza", 'r/sanfrancisco favorite intersection'),
 ('Folsom St & 11th St', 'South of Market', 'Folsom Street', '11th Street', 'love', 1, 'Most bars and foot traffic: Folsom & 11th', 'r/sanfrancisco intersections with most bars'),
 ('Grant Ave & Clay St (Chinatown)', 'Chinatown', 'Grant Avenue', 'Clay Street', 'love', 2, 'Chinatown super close and fun; overall pretty quiet and safe (car break-ins rampant)', 'r/AskSF New to SF; r/sanfrancisco Chinatown/Nob Hill'),
 ('Ocean Ave & Faxon Ave (Ingleside)', 'Oceanview/Merced/Ingleside', 'Ocean Avenue', 'Faxon Avenue', 'love', 1, "Check out Beep's Burgers on Ocean Avenue", 'r/sanfrancisco streets/blocks to explore'),
 ('Mission St & Excelsior Ave', 'Excelsior', 'Mission Street', 'Excelsior Avenue', 'love', 2, "Excelsior Coffee (ube desserts), Glaze Donuts, Do Eat roast duck; Outer Mission/Excelsior border: 'We love it...", 'r/sanfrancisco Excelsior threads'),
 ('Portola Dr at Clipper & Burnett', 'Twin Peaks', 'Portola Drive', 'Burnett Avenue', 'love', 1, 'Driving northeast on Portola right after Clipper and Burnett: the view', 'r/AskSF random intersections'),
 ('Twin Peaks summit', 'Twin Peaks', 'Twin Peaks Boulevard', 'Christmas Tree Point Road', 'love', 2, 'Twin Peaks park for sunrise and sunset; so quiet and peaceful', 'r/sanfrancisco; r/AskSF quiet neighborhoods'),
 ('Turk St & Taylor St (Tenderloin)', 'Tenderloin', 'Turk Street', 'Taylor Street', 'watch', 8, "Avoid the block from Polk to Jones and McAllister to O'Farrell; Turk and Eddy are definitely...", 'r/sanfrancisco worst streets in the Tenderloin'),
 ('6th St & Mission St', 'South of Market', '6th Street', 'Mission Street', 'watch', 4, 'Sixth St between Market and Harrison; avoid the area around Sixth and Mission', 'r/sanfrancisco streets to avoid; Quora'),
 ('7th St & Howard St', 'South of Market', '7th Street', 'Howard Street', 'watch', 2, '7th and Howard is definitely adjacent to really gritty stuff', 'r/sanfrancisco Is SOMA as bad as people say'),
 ('16th St & Mission St (BART)', 'Mission', '16th Street', 'Mission Street', 'watch', 4, 'Avoid a ~2 block radius around the 16th St BART; parts like 16th St and Capp...', 'r/AskSF Mission threads; r/SFBayHousing'),
 ('Van Ness Ave & Geary Blvd', 'Tenderloin', 'Van Ness Avenue', 'Geary Boulevard', 'watch', 3, 'Avoid the triangle formed by Geary, Van Ness and Market; the further from Van Ness the...', 'r/sanfrancisco no-go area; r/AskSF moving from NYC'),
 ('Fillmore St & Geary Blvd (Lower Fillmore)', 'Western Addition', 'Fillmore Street', 'Geary Boulevard', 'watch', 2, "Three blocks north it's really nice, but in that three block radius it's pretty sketchy", 'r/sanfrancisco Living Near the Fillmore'),
 ('Oak St (freeway feeder)', 'Hayes Valley', 'Oak Street', 'Octavia Boulevard', 'watch', 2, 'Oak is basically a highway: one way, multiple lanes; livable but loud on the last block...', 'r/AskSF Alamo Sq vs Panhandle'),
 ('Potrero Ave & 16th St', 'Mission', 'Potrero Avenue', '16th Street', 'watch', 1, 'Safety / livability question near Potrero Ave & 16th St (gritty edge of Mission/Potrero)', 'r/AskSF'),
]
bb="37.70,-122.52,37.83,-122.35"
import time
def run(chunk):
    blocks=[f'way["name"="{a}"]({bb})->.a;way["name"="{b}"]({bb})->.b;node(w.a)(w.b);out;out count;' for _,_,a,b,_,_,_,_ in chunk]
    q="[out:json][timeout:60];"+"".join(blocks); data=urllib.parse.urlencode({"data":q}).encode()
    for attempt in range(4):
        for host in ["https://overpass-api.de/api/interpreter","https://overpass.kumi.systems/api/interpreter"]:
            try:
                req=urllib.request.Request(host,data=data,headers={"User-Agent":"sf-livability-research/0.1"})
                return json.loads(urllib.request.urlopen(req,timeout=90).read())["elements"]
            except Exception as e: print("retry",host,str(e)[:60]); time.sleep(5)
    return None
out=[]; miss=[]
for c0 in range(0,len(P),8):
    chunk=P[c0:c0+8]; els=run(chunk)
    if els is None: miss+= [p[0] for p in chunk]; continue
    i=0; buf=[]
    for el in els:
        if el["type"]=="count":
            label,nb,a,b,kind,w,quote,src=chunk[i]
            if buf:
                lat=sum(e["lat"] for e in buf)/len(buf); lon=sum(e["lon"] for e in buf)/len(buf)
                out.append({"label":label,"nbhd":nb,"lat":round(lat,5),"lon":round(lon,5),"kind":kind,"w":w,"quote":quote,"src":src})
            else: miss.append(label)
            i+=1; buf=[]
        else: buf.append(el)
    print("chunk",c0,"ok",len(out),flush=True); time.sleep(2)
print("geocoded",len(out),"missing",miss)
json.dump(out,open("data/crowd_places.json","w"),indent=1)
