"""HTSR deck from the staff list on utwente.nl/en/bms/htsr/people (pasted by Marc, 14 Dec 2026).
Each person is matched to an OpenAlex profile with a University of Twente affiliation."""
import sys,re,unicodedata
from common import *
UT="I94624287"
# (first name, surname as written on OpenAlex-style, role group)
STAFF=[("Misja","Mikkers","Section chair"),("Ingrid","de Kaste-Krisman","Support staff"),
("Clemens","von Birgelen","Professor"),("Carine","Doggen","Professor"),("Wim","van Harten","Professor"),("Erik","Koffijberg","Professor"),("Maroeska","Rovers","Professor"),("Sabine","Siesling","Professor"),
("Teebah","Abu Zahra","Senior staff"),("Brenda","Voorthuis","Senior staff"),("Freek","van Delft","Senior staff"),("Bilgenur","Erdogan","Senior staff"),("Shiva","Faeghi","Senior staff"),("Anoukh","van Giessen","Senior staff"),("Lieke","Heesink","Senior staff"),("Anneliene","Jonker","Senior staff"),("Michelle","Kip","Senior staff"),("Cindy","Lammertink","Senior staff"),("Anke","Lenferink","Senior staff"),("Marissa","van Maaren","Senior staff"),("Julia","Mikhal","Senior staff"),("Karin","Groothuis-Oudshoorn","Senior staff"),("Xavier","Pouwels","Senior staff"),("Sopany","Saing","Senior staff"),("Janine","van Til","Senior staff"),("Lisette","Nieuwenhuis","Senior staff"),("Ria","Wolkorte","Senior staff"),
("Youssef","Elwan","PhD"),("Sanne","Botter","PhD"),("Michael","Bui","PhD"),("Narcisa","Dobre","PhD"),("Marc","Heinle","PhD"),("Karlijn","Homminga","PhD"),("Sneha","Kannan","PhD"),("Jasper","van Leengoed","PhD"),("Maurits","Lusseveld","PhD"),("Miriam","Mogana","PhD"),("Varun","Pahilaj","PhD"),("Fleur","Porskamp","PhD"),("Merel","Rougoor","PhD"),("Lotte","Staal","PhD"),("Felix","Torrenga","PhD"),
("Zainab","Al-Khayat","External PhD"),("Romijn","Boerlage","External PhD"),("Jasper","ten Dam","External PhD"),("Anneleen","Dekker","External PhD"),("Eline","Dijkman","External PhD"),("Lieke","van Disseldorp","External PhD"),("Lois","Folkert","External PhD"),("Anne-Jet","Jansen","External PhD"),("Gwen","de Jong","External PhD"),("Niels","Kant","External PhD"),("Joyce","Meijer","External PhD"),("Claudia","Meurs","External PhD"),("Martijn","Oude Wolcherink","External PhD"),("Joana","Rodrigues Braz de Carvalho","External PhD"),("Charlotte","Smit","External PhD"),("Romi","Sprengers","External PhD"),("Kevin","Tittel","External PhD"),("Rubin","Verduin","External PhD"),("Daphne","van Vliet","External PhD"),("Lars","Woudstra","External PhD"),
("Marjolein","Brusse-Keizer","External researcher")]
norm=lambda s:re.sub(r"[^a-z ]","",unicodedata.normalize("NFD",s).encode("ascii","ignore").decode().lower().replace("-"," "))
def last(s): return norm(s).split()[-1]
found=[];missing=[]
for fn,sn,role in STAFF:
    key=last(sn)
    cands=[]
    for q in {f"{fn} {sn}",f"{fn} {sn.split('-')[0]}",f"{fn} {sn.split()[-1]}"}:
        cands+=get("/authors",search=q,per_page=25,select=ASEL+",affiliations")["results"]
    def ut(a): return any(x["institution"]["id"].endswith(UT) for x in a.get("affiliations") or [])
    ok=[a for a in cands if ut(a) and key in norm(a["display_name"]) and norm(a["display_name"])[0]==norm(fn)[0]]
    if not ok:
        ok=[a for a in cands if ut(a) and key in norm(a["display_name"])]
    how="UT affiliation"
    if not ok:  # no Twente paper yet: accept only an exact full-name match that is unique
        ex={a["id"]:a for a in cands if norm(a["display_name"])==norm(f"{fn} {sn}")}
        if len(ex)==1: ok=list(ex.values());how="name only"
    if not ok: missing.append(f"{fn} {sn}");continue
    # several UT profiles for one person (e.g. Karin = Catharina Groothuis-Oudshoorn): keep the biggest
    a=max({x["id"]:x for x in ok+[c for c in cands if ut(c) and key in norm(c["display_name"]) and how=="UT affiliation" and len(key)>5]}.values(),key=lambda x:x["cited_by_count"])
    ws=top5(a["id"].split("/")[-1])
    if not a.get("topics") or len(ws)<1: missing.append(f"{fn} {sn} (no papers)");continue
    fid=a["topics"][0]["field"]["id"].split("/")[-1]
    r=card(a,ws,FN.get(fid,a["topics"][0]["field"]["display_name"]))
    r.update(n=f"{fn} {sn}",i="HTSR, University of Twente",role=role,how=how)
    found.append(r);print("ok",how,fn,sn,"->",a["display_name"],a["cited_by_count"],file=sys.stderr)
json.dump({"id":"htsr","n":"HTSR department, University of Twente","cc":"NL","r":found},open(os.path.join(ROOT,"inst","htsr.json"),"w"),ensure_ascii=False,separators=(",",":"))
print("found",len(found),"missing",missing)
