"""Institution deck: researchers whose current OpenAlex institution is the given one -> inst/<id>.json
Usage: python scripts/institution.py I94624287 [min_citations]"""
from common import *
from concurrent.futures import ThreadPoolExecutor
iid=sys.argv[1];minc=int(sys.argv[2]) if len(sys.argv)>2 else 1000
inst=get(f"/institutions/{iid}",select="id,display_name,country_code")
cands=[];page=1
while True:  # page= paging (cursor paging needs an API key)
    r=get("/authors",filter=f"last_known_institutions.id:{iid},cited_by_count:>{minc},works_count:>20",per_page=200,page=page,sort="cited_by_count:desc",select=ASEL+",affiliations")
    cands+=r["results"]
    if len(r["results"])<200 or page>=20: break
    page+=1
def ok(a):
    # at least 3 years with this affiliation: drops profiles that picked it up from one stray paper
    yrs=[y for x in a.get("affiliations") or [] if x["institution"]["id"].endswith(iid) for y in x["years"]]
    h=a["summary_stats"]["h_index"]
    return len(set(yrs))>=3 and a.get("topics") and a["cited_by_count"]<=40*h*h
def one(a):
    ws=top5(a["id"].split("/")[-1])
    if len(ws)<3 or sum(p[4]>=100 for p in ws)>=3: return None
    fid=a["topics"][0]["field"]["id"].split("/")[-1]
    r=card(a,ws,FN.get(fid,a["topics"][0]["field"]["display_name"]))
    r["i"]=inst["display_name"]
    return r
keep=[a for a in cands if ok(a)]
with ThreadPoolExecutor(5) as ex: out=[r for r in ex.map(one,keep) if r]
os.makedirs(os.path.join(ROOT,"inst"),exist_ok=True)
json.dump({"id":iid,"n":inst["display_name"],"cc":inst.get("country_code"),"r":out},open(os.path.join(ROOT,"inst",iid+".json"),"w"),ensure_ascii=False,separators=(",",":"))
print(inst["display_name"],"candidates",len(cands),"kept",len(out))
