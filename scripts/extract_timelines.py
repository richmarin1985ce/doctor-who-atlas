"""Conservative candidate extraction; no inferred dates are published as canon."""
import json, re, pathlib, urllib.request, urllib.parse, time
ROOT=pathlib.Path("data/index")
ROOT.mkdir(parents=True,exist_ok=True)
API="https://en.wikipedia.org/w/api.php?"
def query(**params):
    req=urllib.request.Request(API+urllib.parse.urlencode(dict(format="json",**params)),headers={"User-Agent":"DoctorWhoAtlas/0.1 (https://github.com/richmarin1985ce/doctor-who-atlas)"})
    with urllib.request.urlopen(req,timeout=40) as response:
        data=json.load(response)
    if "error" in data: raise RuntimeError(data["error"])
    time.sleep(0.5)
    return data
def category(title):
    params=dict(action="query",list="categorymembers",cmtitle=title,cmlimit="max",cmnamespace="0")
    while True:
        data=query(**params)
        yield from data.get("query",{}).get("categorymembers",[])
        if "continue" not in data: break
        params.update(data["continue"])
out=ROOT/"timeline_candidates.json"
records=json.loads(out.read_text()) if out.exists() else {}
pages={}
for cat in ["Category:First Doctor serials","Category:Second Doctor serials","Category:Third Doctor serials","Category:Fourth Doctor serials","Category:Fifth Doctor serials","Category:Sixth Doctor serials","Category:Seventh Doctor serials","Category:Ninth Doctor episodes","Category:Tenth Doctor episodes","Category:Eleventh Doctor episodes","Category:Twelfth Doctor episodes","Category:Thirteenth Doctor episodes","Category:Fourteenth Doctor episodes","Category:Fifteenth Doctor episodes"]:
    for p in category(cat): pages[p["pageid"]]=p
for pid,p in sorted(pages.items()):
    key=str(pid)
    meta=query(action="query",pageids=pid,prop="revisions",rvprop="ids|timestamp")
    rev=meta["query"]["pages"][key]["revisions"][0]
    if records.get(key,{}).get("revision")==rev["revid"]: continue
    full=query(action="query",pageids=pid,prop="extracts",explaintext=1)["query"]["pages"][key].get("extract","")
    plot=re.search(r"(?ms)^== (?:Plot|Synopsis) ==\s*(.*?)(?=^== [^=].*? ==\s*$|\Z)",full)
    body=plot.group(1) if plot else ""
    candidates=[]
    for sentence in re.split(r"(?<=[.!?])\s+",body):
        for m in re.finditer(r"\b(?:[1-9][0-9]{3,5}(?:\s*(?:BC|BCE|AD|CE))?|[0-9]{1,3}(?:st|nd|rd|th) century|[0-9]{1,3}\s*(?:BC|BCE|AD|CE))\b",sentence):
            candidates.append({"date_expression":m.group(),"section":"Plot or Synopsis","status":"unverified","location":None,"character_order":None})
    records[key]={"title":p["title"],"revision":rev["revid"],"source":"https://en.wikipedia.org/w/index.php?oldid="+str(rev["revid"]),"license":"CC BY-SA; source attribution via revision","plot_found":bool(plot),"candidates":candidates}
    out.write_text(json.dumps(records,ensure_ascii=False,indent=2,sort_keys=True)+"\n")
