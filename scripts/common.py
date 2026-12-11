import json, os, sys, time, urllib.request, urllib.parse
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B="https://api.openalex.org"
KEY=os.environ.get("OPENALEX_KEY","")
def get(path, **q):
    if KEY: q["api_key"]=KEY
    url=B+path+"?"+urllib.parse.urlencode(q)
    for a in range(6):
        try:
            with urllib.request.urlopen(url, timeout=60) as r: return json.load(r)
        except Exception as e:
            print("retry",a,e,file=sys.stderr); time.sleep(2+4*a)
    raise SystemExit("fail "+path)
FN={"27":"Medicine","20":"Economics","17":"Computer science","32":"Psychology","31":"Physics","16":"Chemistry","13":"Biology","33":"Social sciences","26":"Mathematics","28":"Neuroscience","12":"Humanities","22":"Engineering","23":"Environment"}
def top5(aid):
    w=get("/works",filter=f"author.id:{aid}",sort="cited_by_count:desc",per_page=5,select="title,publication_year,cited_by_count,primary_location,authorships")
    return [[x["title"] or "Untitled",x["publication_year"],x["cited_by_count"],((x.get("primary_location") or {}).get("source") or {}).get("display_name") or "",len(x.get("authorships") or [])] for x in w["results"]]
def start_year(aid):
    """First year by which the author has 3 works (ignores stray misattributed early papers)."""
    g=get("/works",filter=f"author.id:{aid}",group_by="publication_year")["group_by"]
    n=0
    for y,c in sorted((int(x["key"]),x["count"]) for x in g if str(x["key"]).isdigit()):
        n+=c
        if n>=3: return y
    return None
def card(a,ws,f):
    cy={x["year"]:x["cited_by_count"] for x in a.get("counts_by_year") or []}
    last=max(cy) if cy else 0
    inst=(a.get("last_known_institutions") or [{}]);inst=inst[0] if inst else {}
    return dict(id=a["id"].split("/")[-1],n=a["display_name"],f=f,c=a["cited_by_count"],h=a["summary_stats"]["h_index"],w=a["works_count"],
        i=inst.get("display_name",""),cc=inst.get("country_code") or "",t=[t["display_name"] for t in a["topics"][:4]],p=ws,sf=a["topics"][0]["subfield"]["display_name"],
        y=start_year(a["id"].split("/")[-1]),cy=[cy.get(y,0) for y in range(last-9,last+1)] if cy else [],cl=last)
ASEL="id,orcid,display_name,cited_by_count,summary_stats,topics,last_known_institutions,works_count,counts_by_year"

def portraits(qids):
    """Wikidata P18 image -> Wikimedia Commons thumbnail URL, by Q id."""
    out={}
    for k in range(0,len(qids),200):
        vals=" ".join("wd:"+q for q in qids[k:k+200])
        q="SELECT ?p ?img WHERE { VALUES ?p { %s } ?p wdt:P18 ?img }"%vals
        url="https://query.wikidata.org/sparql?"+urllib.parse.urlencode({"query":q,"format":"json"})
        for a in range(3):
            try:
                d=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"cited-by-game/1.0 (GitHub Actions)"}),timeout=120));break
            except Exception as e: print("p18 retry",e,file=sys.stderr);time.sleep(10);d=None
        for b in (d or {"results":{"bindings":[]}})["results"]["bindings"]:
            f=urllib.parse.unquote(b["img"]["value"].split("/")[-1])
            out.setdefault(b["p"]["value"].split("/")[-1],"https://commons.wikimedia.org/wiki/Special:FilePath/"+urllib.parse.quote(f)+"?width=200")
    return out
