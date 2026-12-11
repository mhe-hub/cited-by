"""Easy/Medium/Hard decks: Wikidata people with ORCID, ranked by Wikipedia sitelinks, matched to OpenAlex -> famous.json"""
from common import *
from concurrent.futures import ThreadPoolExecutor
OCC={"Q169470":"Physics","Q593644":"Chemistry","Q188094":"Economics","Q170790":"Mathematics","Q212980":"Psychology","Q82594":"Computer science","Q864503":"Biology","Q39631":"Medicine","Q2306091":"Social sciences","Q4964182":"Humanities","Q201788":"Humanities","Q6337803":"Neuroscience","Q81096":"Engineering","Q901":"","Q1650915":"","Q3055126":"Biology","Q11063":"Physics","Q14467526":"Humanities","Q1238570":"Social sciences","Q15319501":"Environment","Q520549":"Environment"}
wd={}
for occ in OCC:  # one query per occupation; a single global ORCID query times out
    q="SELECT ?p ?o ?s ?l WHERE { ?p wdt:P106 wd:%s; wdt:P496 ?o; wikibase:sitelinks ?s . FILTER(?s >= 6) ?p rdfs:label ?l FILTER(lang(?l)=\"en\") }"%occ
    url="https://query.wikidata.org/sparql?"+urllib.parse.urlencode({"query":q,"format":"json"})
    for a in range(3):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"cited-by-game/1.0 (GitHub Actions)"}),timeout=120));break
        except Exception as e: print(occ,"retry",e,file=sys.stderr);time.sleep(10);d=None
    for b in (d or {"results":{"bindings":[]}})["results"]["bindings"]:
        wd.setdefault(b["o"]["value"].upper(),dict(q=b["p"]["value"].split("/")[-1],s=int(b["s"]["value"]),l=b["l"]["value"]))
    print(occ,len(wd),file=sys.stderr);time.sleep(1)
keys=list(wd);authors=[]
for k in range(0,len(keys),50):
    authors+=get("/authors",filter="orcid:"+"|".join(keys[k:k+50]),per_page=100,select=ASEL)["results"]
def one(a):
    v=wd.get((a.get("orcid") or "").split("/")[-1].upper())
    if not v or a["cited_by_count"]<300 or not a.get("topics"): return None
    ws=top5(a["id"].split("/")[-1])
    if len(ws)<3: return None
    fid=a["topics"][0]["field"]["id"].split("/")[-1]
    r=card(a,ws,FN.get(fid,a["topics"][0]["field"]["display_name"]));r.update(n=v["l"],s=v["s"],q=v["q"]);return r
with ThreadPoolExecutor(5) as ex: out=[r for r in ex.map(one,authors) if r]
best={}
for r in out:
    if r["q"] not in best or r["c"]>best[r["q"]]["c"]: best[r["q"]]=r
out=list(best.values())
img=portraits([r["q"] for r in out])
for r in out:
    if r["q"] in img: r["img"]=img[r["q"]]
if len(out)<2000: raise SystemExit(f"only {len(out)} famous researchers, keeping the old file")
json.dump(out,open(os.path.join(ROOT,"famous.json"),"w"),ensure_ascii=False,separators=(",",":"));print("famous",len(out))
