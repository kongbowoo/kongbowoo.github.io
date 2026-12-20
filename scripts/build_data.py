#!/usr/bin/env python3
"""Build public Tech Lab datasets from reviewed repository sources."""
import json, re, os, urllib.request
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, tostring
ROOT=Path(__file__).resolve().parents[1]
def read(p): return json.loads((ROOT/p).read_text(encoding="utf-8"))
def write(p,v):
    (ROOT/p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
projects=read("data/projects.json")
patents=read("data/patents.json")
assert len({p["repo"] for p in projects})==len(projects)
assert len({p["id"] for p in patents})==len(patents)
for p in patents:
    assert p["url"].startswith("https://")
    assert p["region"] in ("CN","WO")
    for key in ("application_date","publication_date"):
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}",p[key]),p["id"]
# Only explicitly approved article IDs may enter the public index.
approved=read("data/published-articles.json")
assert len(set(approved))==len(approved)
notes=[]
for ident in approved:
    assert re.fullmatch(r"[a-z0-9-]+",ident)
    body=(ROOT/"knowledge/articles"/(ident+".md")).read_text(encoding="utf-8")
    header=re.match(r"^---\r?\n(.*?)\r?\n---\r?\n",body,re.S)
    assert header,ident
    fields=dict(line.split(":",1) for line in header[1].splitlines() if ":" in line)
    def value(k): return fields[k].strip().strip('"')
    tags=json.loads(fields["tags"])
    assert isinstance(tags,list) and all(isinstance(x,str) for x in tags)
    notes.append(dict(id=ident,title=value("title"),category=value("category"),tags=tags,date=value("date"),status=value("status"),body=body))
write("knowledge/articles.json",notes)
write("knowledge/index.json",[{k:v for k,v in n.items() if k!="body"} for n in notes])
write("data/stats.json",dict(projects=len(projects),articles=len(notes),patents=len(patents)))
search=[dict(title=p["zh"],title_en=p["name"],text=p["desc"]+" "+p["zhDesc"]+" "+p["stack"],url="https://github.com/kongbowoo/"+p["repo"],kind="project") for p in projects]
search += [dict(title=n["title"],text=n["body"],url="/knowledge/#"+n["id"],kind="article") for n in notes]
search += [dict(title=p["title"],text=p["id"]+" "+p["summary"],url="/patents/#"+p["id"],kind="patent") for p in patents]
write("data/search.json",search)
rss=Element("rss",version="2.0")
channel=SubElement(rss,"channel")
for k,v in [("title","John's Tech Lab"),("link","https://kongbowoo.github.io/"),("description","Public research notes")]: SubElement(channel,k).text=v
for n in notes:
    item=SubElement(channel,"item")
    link="https://kongbowoo.github.io/knowledge/#"+n["id"]
    for k,v in [("title",n["title"]),("link",link),("guid",link),("description","Research note: "+n["category"]+" ("+n["status"]+")")]: SubElement(item,k).text=v
(ROOT/"feed.xml").write_bytes(tostring(rss,encoding="utf-8",xml_declaration=True))
if os.getenv("SYNC_GITHUB")=="1":
    try:
        req=urllib.request.Request("https://api.github.com/users/kongbowoo/repos?per_page=100",headers={"Accept":"application/vnd.github+json","User-Agent":"TechLab-build"})
        token=os.getenv("GH_TOKEN")
        if token: req.add_header("Authorization","Bearer "+token)
        with urllib.request.urlopen(req,timeout=20) as response: repos=json.load(response)
        allowed={p["repo"] for p in projects}
        metrics={r["name"]:{k:r.get(k) for k in ("stargazers_count","forks_count","language","pushed_at")} for r in repos if r["name"] in allowed and not r.get("private")}
        if not metrics: raise ValueError("No matching public repositories")
        write("data/github-metrics.json",metrics)
    except Exception as exc:
        print("GitHub sync unavailable; keeping previous snapshot:",type(exc).__name__)
print(f"Built {len(projects)} projects, {len(notes)} articles, {len(patents)} patent publications")
