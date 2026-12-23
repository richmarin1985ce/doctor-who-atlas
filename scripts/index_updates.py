import json, pathlib, urllib.request, urllib.parse, datetime
from xml.etree import ElementTree as ET
root=pathlib.Path("data/index"); root.mkdir(parents=True,exist_ok=True)
statefile=root/"state.json"
state=json.loads(statefile.read_text()) if statefile.exists() else {}
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
def fetch(url):
    req=urllib.request.Request(url,headers={"User-Agent":"DoctorWhoAtlas/0.1 (https://github.com/richmarin1985ce/doctor-who-atlas)"})
    with urllib.request.urlopen(req,timeout=30) as r: return r.read()
def save(name,items):
    p=root/(name+".json"); old=json.loads(p.read_text()) if p.exists() else {}
    for item in items: old[str(item["id"])]=item
    p.write_text(json.dumps(old,ensure_ascii=False,indent=2,sort_keys=True)+"\n")
try:
    # Watch changes to the Doctor Who article and its linked articles, not the entire encyclopedia.
    api="https://en.wikipedia.org/w/api.php?"
    params={"action":"query","list":"recentchanges","rctype":"edit|new","rclimit":"100","rcprop":"title|ids|timestamp","format":"json","rcnamespace":"0","rctag":"","rcdir":"older"}
    # Related changes scoped to links from the central article.
    params={"action":"query","generator":"links","titles":"Doctor Who","gpllimit":"max","gplnamespace":"0","prop":"revisions","rvprop":"ids|timestamp","format":"json"}
    items=[]
    while True:
        result=json.loads(fetch(api+urllib.parse.urlencode(params)))
        if "error" in result: raise RuntimeError(result["error"])
        for page in result.get("query",{}).get("pages",{}).values():
            for rev in page.get("revisions",[]):
                items.append({"id":rev["revid"],"title":page["title"],"timestamp":rev["timestamp"],"url":"https://en.wikipedia.org/w/index.php?oldid="+str(rev["revid"]),"status":"review","license":"CC BY-SA (verify page terms)"})
        if "continue" not in result: break
        params.update(result["continue"])
    save("wikipedia",items); state["wikipedia"]={"last_success":now}
except Exception as e:
    print("Wikipedia:",e); state["wikipedia_error"]=str(e)
statefile.write_text(json.dumps(state,indent=2,sort_keys=True)+"\n")
