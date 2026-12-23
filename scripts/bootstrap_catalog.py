import json, pathlib, urllib.request, urllib.parse, time
root=pathlib.Path("data/index"); root.mkdir(parents=True,exist_ok=True)
catalog=json.loads(pathlib.Path("data/source_catalog.json").read_text())
out=root/"baseline_catalog.json"
records=json.loads(out.read_text()) if out.exists() else {}
for source in catalog["sources"]:
    url=source["url"]
    if not url.startswith("https://en.wikipedia.org/wiki/"): continue
    title=urllib.parse.unquote(url.split("/wiki/",1)[1]).replace("_"," ")
    params=dict(action="query",titles=title,prop="links|revisions",plnamespace=0,pllimit="max",rvprop="ids|timestamp",format="json")
    links=set(); revision=None; status="complete"
    try:
        while True:
            req=urllib.request.Request("https://en.wikipedia.org/w/api.php?"+urllib.parse.urlencode(params),headers={"User-Agent":"DoctorWhoAtlas/0.1 (https://github.com/richmarin1985ce/doctor-who-atlas)"})
            with urllib.request.urlopen(req,timeout=40) as r: data=json.load(r)
            if "error" in data: raise RuntimeError(data["error"])
            for page in data.get("query",{}).get("pages",{}).values():
                if "missing" in page: raise RuntimeError("Missing source page")
                links.update(p["title"] for p in page.get("links",[]))
                if page.get("revisions"): revision=page["revisions"][0]["revid"]
            if "continue" not in data: break
            params.update(data["continue"]); time.sleep(0.5)
    except Exception as e:
        status="error: "+str(e)
        if url in records: links.update(records[url]["linked_titles"])
    records[url]={"medium":source["medium"],"revision":revision,"status":status,"linked_titles":sorted(links),"classification":"discovery candidates, not verified stories"}
    out.write_text(json.dumps(records,indent=2,ensure_ascii=False,sort_keys=True)+"\n")
