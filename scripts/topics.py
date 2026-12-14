"""Adds each researcher's top 10 OpenAlex topics (r["ta"], short ids) to every deck (famous.json, pool.json, inst/*.json),
and writes inst/topics.json: topic id -> [name, subfield, field, keywords] for topic search in the page."""
from common import *
import glob
TOP={}
paths=[os.path.join(ROOT,"famous.json"),os.path.join(ROOT,"pool.json")]+glob.glob(os.path.join(ROOT,"inst","*.json"))
for path in paths:
    if path.endswith(("index.json","topics.json")): continue
    d=json.load(open(path));rs=d["r"] if isinstance(d,dict) else d;ids=[r["id"] for r in rs];tops={}
    for k in range(0,len(ids),50):
        for a in get("/authors",filter="openalex:"+"|".join(ids[k:k+50]),per_page=50,select="id,topics")["results"]:
            tops[a["id"].split("/")[-1]]=[t["id"].split("/")[-1] for t in (a.get("topics") or [])[:10]]
    for r in rs:
        r["ta"]=tops.get(r["id"],[]);TOP.update({t:None for t in r["ta"]})
    json.dump(d,open(path,"w"),ensure_ascii=False,separators=(",",":"))
    print(os.path.basename(path),len(rs),file=sys.stderr)
ids=list(TOP)
for k in range(0,len(ids),50):
    for t in get("/topics",filter="ids.openalex:"+"|".join(ids[k:k+50]),per_page=50,select="id,display_name,subfield,field,keywords")["results"]:
        TOP[t["id"].split("/")[-1]]=[t["display_name"],t["subfield"]["display_name"],t["field"]["display_name"],[x["display_name"] for x in t.get("keywords") or []]]
TOP={k:v for k,v in TOP.items() if v}
json.dump(TOP,open(os.path.join(ROOT,"inst","topics.json"),"w"),ensure_ascii=False,separators=(",",":"))
print("topics",len(TOP))
