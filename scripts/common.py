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
def card(a,ws,f):
    inst=(a.get("last_known_institutions") or [{}]);inst=inst[0] if inst else {}
    return dict(id=a["id"].split("/")[-1],n=a["display_name"],f=f,c=a["cited_by_count"],h=a["summary_stats"]["h_index"],w=a["works_count"],
        i=inst.get("display_name",""),cc=inst.get("country_code") or "",t=[t["display_name"] for t in a["topics"][:4]],p=ws)
ASEL="id,orcid,display_name,cited_by_count,summary_stats,topics,last_known_institutions,works_count"
