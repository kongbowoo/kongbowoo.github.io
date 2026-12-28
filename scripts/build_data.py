#!/usr/bin/env python3
"""Build public Tech Lab datasets from reviewed repository sources."""
import json, re, os, urllib.request
from datetime import date, datetime, timezone
from email.utils import format_datetime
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
        date.fromisoformat(p[key])
    assert p["application_date"] <= p["publication_date"],p["id"]
    if p.get("legal_status"):
        assert p.get("verified_at") and p.get("status_source","").startswith("https://"),p["id"]
        date.fromisoformat(p["verified_at"])
# Only explicitly approved article IDs may enter the public index.
approved=read("data/published-articles.json")
# Explicitly public Markdown may opt in without editing an index.
for file in sorted((ROOT/"knowledge/articles").glob("*.md")):
    header=re.match(r"^---\r?\n(.*?)\r?\n---\r?\n",file.read_text(encoding="utf-8"),re.S)
    if header and re.search(r"^publish:\s*true\s*$",header[1],re.M) and file.stem not in approved:
        approved.append(file.stem)
assert len(set(approved))==len(approved)
notes=[]
for ident in approved:
    assert re.fullmatch(r"[a-z0-9-]+",ident)
    body=(ROOT/"knowledge/articles"/(ident+".md")).read_text(encoding="utf-8")
    header=re.match(r"^---\r?\n(.*?)\r?\n---\r?\n",body,re.S)
    assert header,ident
    fields=dict(line.split(":",1) for line in header[1].splitlines() if ":" in line)
    def value(k): return fields[k].strip().strip('"')
    date.fromisoformat(value("date"))
    assert value("title") and value("category")
    tags=json.loads(fields["tags"])
    assert isinstance(tags,list) and all(isinstance(x,str) for x in tags)
    notes.append(dict(id=ident,title=value("title"),category=value("category"),tags=tags,date=value("date"),status=value("status"),body=body))
# Import only the checked public blog snapshot; preserve existing site notes.
if (ROOT/"knowledge/blog-snapshot.json").is_file():
    imported=read("knowledge/blog-snapshot.json")
    for n in imported:
        assert re.fullmatch(r"blog-[a-z0-9-]+",n["id"]) and n["status"]=="published"
        assert n["source_url"].startswith("https://github.com/kongbowoo/blog/blob/master/")
        assert all((ROOT/path.lstrip("/")).is_file() for path in re.findall(r"!\[[^\]]*\]\((/knowledge/blog-assets/[^)]+)\)",n["body"]))
    notes.extend(imported)
assert len({n["id"] for n in notes})==len(notes)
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
for n in sorted(notes,key=lambda x:x["date"],reverse=True):
    item=SubElement(channel,"item")
    SubElement(item,"pubDate").text=format_datetime(datetime.fromisoformat(n["date"]).replace(tzinfo=timezone.utc))
    link="https://kongbowoo.github.io/knowledge/#"+n["id"]
    for k,v in [("title",n["title"]),("link",link),("guid",link),("description","Research note: "+n["category"]+" ("+n["status"]+")")]: SubElement(item,k).text=v
(ROOT/"feed.xml").write_bytes(tostring(rss,encoding="utf-8",xml_declaration=True))
if os.getenv("SYNC_GITHUB")=="1":
    try:
        repos=[]
        for page in range(1,101):
            req=urllib.request.Request(f"https://api.github.com/users/kongbowoo/repos?per_page=100&page={page}",headers={"Accept":"application/vnd.github+json","User-Agent":"TechLab-build"})
            token=os.getenv("GH_TOKEN")
            if token: req.add_header("Authorization","Bearer "+token)
            with urllib.request.urlopen(req,timeout=20) as response: batch=json.load(response)
            if not isinstance(batch,list): raise ValueError("Invalid API response")
            repos.extend(batch)
            if len(batch)<100: break
        allowed={p["repo"] for p in projects}
        public=[r for r in repos if not r.get("private")]
        metrics={r["name"]:{k:r.get(k) for k in ("stargazers_count","forks_count","language","pushed_at")} for r in public if r["name"] in allowed}
        if not metrics: raise ValueError("No matching public repositories")
        write("data/github-metrics.json",metrics)
        candidates=[{k:r.get(k) for k in ("name","html_url","description","language","pushed_at")} for r in public if r["name"] not in allowed and not r.get("fork") and not r.get("archived") and r["name"]!="kongbowoo.github.io"]
        write("data/repository-candidates.json",sorted(candidates,key=lambda x:x["name"]))
    except Exception as exc:
        print("GitHub sync unavailable; keeping previous snapshot:",type(exc).__name__)
        raise
print(f"Built {len(projects)} projects, {len(notes)} articles, {len(patents)} patent publications")


# Generate resilient page snapshots from the same authoritative data.
from html import escape
def esc(v): return escape(str(v),quote=True)
def replace_block(path,key,content):
    target=ROOT/path
    source=target.read_text(encoding="utf-8")
    start="<!-- BEGIN GENERATED "+key+" -->"
    end="<!-- END GENERATED "+key+" -->"
    assert source.count(start)==source.count(end)==1,path
    a=source.index(start)+len(start)
    b=source.index(end,a)
    target.write_text(source[:a]+content+source[b:],encoding="utf-8")
rows=[]
for i,p in enumerate(projects,1):
    rows.append(f'<article class="project-row"><span class="project-index">{i:02d}</span><div class="project-main"><span class="eyebrow">{esc(p["category"]+" / "+p["stack"])}</span><h3 data-zh="{esc(p["zh"])}" data-en="{esc(p["name"])}">{esc(p["zh"])}</h3><p data-zh="{esc(p["zhDesc"])}" data-en="{esc(p["desc"])}">{esc(p["zhDesc"])}</p></div><a class="project-link" href="https://github.com/kongbowoo/{esc(p["repo"])}" data-zh="查看项目 ↗" data-en="View repository ↗">查看项目 ↗</a></article>')
for path in ("index.html","lab/index.html"):
    replace_block(path,"PROJECTS","".join(rows))
def snapshot(data):
    return json.dumps(data,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
replace_block("knowledge/index.html","ARTICLES",'<script type="application/json" id="article-snapshot">'+snapshot(notes)+'</script>')
replace_block("patents/index.html","PATENTS",'<script type="application/json" id="patent-snapshot">'+snapshot(patents)+'</script>')
print("Generated page fallback snapshots")
