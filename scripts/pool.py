"""Expert deck: random OpenAlex researchers with ORCID, by field and citation band -> pool.json"""
from common import *
from concurrent.futures import ThreadPoolExecutor
BANDS=["2000-10000","10001-40000","40001-3000000"]
seed=time.strftime("%Y%W")  # new sample each week
todo={}
for fid,fn in FN.items():
    for bi,b in enumerate(BANDS):
        for s in ("a","b"):
            r=get("/authors",filter=f"cited_by_count:{b},has_orcid:true,works_count:>15,topics.field.id:{fid}",sample=100,seed=f"{seed}{s}{fid}{bi}",per_page=100,select=ASEL)
            for a in r["results"]:
                if a.get("topics") and a["topics"][0]["field"]["id"].split("/")[-1]==fid: todo.setdefault(a["id"],(a,fn))
    print(fn,len(todo),file=sys.stderr)
def one(x):
    a,fn=x;ws=top5(a["id"].split("/")[-1])
    return card(a,ws,fn) if len(ws)>=3 else None
with ThreadPoolExecutor(5) as ex: out=[r for r in ex.map(one,todo.values()) if r]
if len(out)<1000: raise SystemExit(f"only {len(out)} researchers, keeping the old file")
json.dump(out,open(os.path.join(ROOT,"pool.json"),"w"),ensure_ascii=False,separators=(",",":"));print("pool",len(out))
