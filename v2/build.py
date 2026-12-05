#!/usr/bin/env python3
"""Build a portable, static journal preview. No publishing or network access."""
import argparse, json, re, html, shutil
from pathlib import Path
from datetime import date
import markdown

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"v2/data"
def load(name,key):
    return json.loads((DATA/(name+".json")).read_text(encoding="utf-8"))[key]
def esc(s): return html.escape(str(s),quote=True)
def slug(s): return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
def render(s): return markdown.markdown(s,extensions=["extra","toc","sane_lists"])
def read(p): return p.read_text(encoding="utf-8")
def title(s): return s.splitlines()[0].lstrip("# ").strip()
def link(url,label): return '<a href="'+esc(url)+'">'+esc(label)+'</a>'
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--output",default=str(ROOT/"v2-preview"))
    ap.add_argument("--production",action="store_true",help="Generate production styling and preserve legacy journal URLs")
    ap.add_argument("--review",action="store_true",help="Include public-source unreviewed candidates in a local review build")
    args=ap.parse_args()
    if args.production and args.review: ap.error("Production cannot include review candidates")
    out=Path(args.output).resolve()
    if out==ROOT or ROOT not in out.parents or out.name not in ("v2-preview","v2-review"):
        raise ValueError("Use an isolated v2-preview or v2-review directory inside the repository")
    projects=load("projects","projects"); activities=load("activities","activities")
    artifacts=load("artifacts","artifacts"); metrics=load("metrics","observations")
    for rows in (projects,activities,artifacts,metrics):
        ids=[r["id"] for r in rows]
        assert len(ids)==len(set(ids)), "Duplicate ID"
    states={"featured","standard","archived","hidden"}
    assert all(x.get("display","standard") in states for x in projects+artifacts), "Invalid display state"
    pids={p["id"] for p in projects}
    projects=[p for p in projects if p.get("display")!="hidden"]
    activities=[a for a in activities if a.get("project_id") is None or a["project_id"] in {p["id"] for p in projects}]
    for r in activities+artifacts+metrics:
        assert r.get("project_id") is None or r["project_id"] in pids, "Invalid project reference"
    weeks={p.stem:read(p) for p in sorted((ROOT/"journal").glob("????-??-??.md"),reverse=True)}
    for d in weeks: date.fromisoformat(d)
    for a in activities:
        assert a["journal_date"] in weeks and ("## "+a["section"]) in weeks[a["journal_date"]].splitlines(), "Missing source section"
    if out.exists(): shutil.rmtree(out)
    out.mkdir()
    shutil.copyfile(ROOT/"v2/site.css",out/"site.css")
    if args.production:
        for folder in ("journal","archive"):
            for source in (ROOT/folder).glob("*.md"):
                dest=out/folder/source.name; dest.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(source,dest)
        for name in ("initiatives.md","resources.md","index.md"):
            if (ROOT/name).is_file(): shutil.copyfile(ROOT/name,out/name)
        if (ROOT/"assets").is_dir(): shutil.copytree(ROOT/"assets",out/"assets")
    shutil.copyfile(ROOT/"v2/search.js",out/"search.js")
    def page(path,heading,body,depth=0):
        prefix="../"*depth
        nav="".join(link(prefix+u,t) for u,t in [("index.html","Journal"),("projects/index.html","Projects"),("artifacts/index.html","Artifacts"),("archive/index.html","Archive")])
        p=out/path; p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+esc(heading)+' | Professional knowledge repository</title><link rel="stylesheet" href="'+prefix+'site.css"></head><body><header><div class="shell"><p class="eyebrow">CITL AI STRATEGIST'+('' if args.production else ' · DEVELOPMENT PREVIEW')+'</p><a class="brand" href="'+prefix+'index.html">Weekly Journal</a><nav aria-label="Main navigation">'+nav+'</nav></div></header><main class="shell">'+('' if path=='index.html' else '<h1>'+esc(heading)+'</h1>')+body+'</main><footer class="shell">Personal professional record'+('' if args.production else ' · Development preview')+' · Not an official university publication<div class="management-links" aria-label="Management tools">'+link(prefix+"reports/index.html","Reports")+' · '+link(prefix+"artifacts/index.html?manage=1","Manage artifacts")+' · '+link(prefix+"projects/index.html?manage=1","Manage projects")+'</div></footer><script src="'+prefix+'search.js"></script></body></html>',encoding="utf-8")
    def controls(label,options):
        return '<div class="filters"><label>Search <input type="search" id="query" placeholder="Search titles and descriptions"></label><label>'+esc(label)+' <select id="category"><option value="">All</option>'+''.join('<option>'+esc(o)+'</option>' for o in sorted(set(options)))+'</select></label><p id="count" aria-live="polite"></p></div>'
    def card(heading,body,category="",search=""):
        return '<article class="item" data-category="'+esc(category)+'" data-search="'+esc(search)+'"><h2>'+heading+'</h2>'+body+'</article>'
    # Preserve original Markdown; enhance only rendered journal presentation.
    journal_related={
        ("2026-12-04","the-learning-brain-development"):["learning-brain:site/index.html"],
        ("2026-11-20","the-learning-brain-november-19"):["learning-brain:site/index.html"],
        ("2026-12-04","ai-faculty-development-communications-submitted-for-review"):["citl:Studio/Summer_AI_Studio_Outcomes_2026.html"],
        ("2026-11-13","november-9-assessment-workshop-delivered"):["citl:Studio/Summer_AI_Studio_Outcomes_2026.html"],
        ("2026-11-06","assessment-workshop-and-project-library-preparation"):["citl:Studio/Summer_AI_Studio_Outcomes_2026.html"],
    }
    import hashlib
    approved_artifacts={a["id"]:a for a in artifacts if a.get("visibility")=="public" and a.get("review_status")=="approved" and a.get("display")!="hidden"}
    journal_captures=ROOT/"v2-captures"
    journal_manifest=json.loads((journal_captures/"results.json").read_text()) if (journal_captures/"results.json").exists() else {}
    def journal_html(d,s,prefix=""):
        raw=render("\n".join(s.splitlines()[1:]))
        pieces=re.split(r'(<h2 id="([^"]+)">.*?</h2>)',raw,flags=re.S)
        result=pieces[0]
        for i in range(1,len(pieces),3):
            heading,anchor,body=pieces[i:i+3]
            thumbs=[]
            for aid in journal_related.get((d,anchor),[]):
                a=approved_artifacts.get(aid)
                c=journal_manifest.get(aid,{})
                name=c.get("thumbnail")
                if not a or c.get("status")!="reachable" or not name or not re.fullmatch(r"[a-f0-9]{16}\.jpg",name) or not (journal_captures/name).is_file(): continue
                (out/"thumbnails").mkdir(exist_ok=True)
                shutil.copyfile(journal_captures/name,out/"thumbnails"/name)
                target=prefix+"artifacts/index.html#artifact-"+hashlib.sha256(aid.encode()).hexdigest()[:16]
                thumbs.append('<a class="journal-thumb" href="'+esc(target)+'"><img loading="lazy" src="'+esc(prefix+"thumbnails/"+name)+'" alt="'+esc(a["title"])+' screenshot"><span>'+esc(a["title"])+'</span></a>')
            gallery=('<div class="journal-thumbs" aria-label="Related artifact previews">'+''.join(thumbs)+'</div>') if thumbs else ""
            first=re.match(r'\s*(<p>.*?</p>)(.*)',body,flags=re.S)
            if first and first.group(2).strip() and (len(re.sub(r"<[^>]+>","",body).split())>=100 or "<ul>" in body or "<ol>" in body):
                body=first.group(1)+gallery+'<details class="journal-more"><summary>Read full section</summary><div class="journal-expanded">'+first.group(2)+'</div></details>'
            else: body=body+gallery
            result+='<section class="journal-section">'+heading+body+'</section>'
        return result
    for d,s in weeks.items():
        page("journal/"+d+".html",title(s),journal_html(d,s,"../"),1)
    recent=list(weeks.items())
    profile='<section class="profile"><p class="role">Associate Director, AI Strategist · Center for Innovation in Teaching &amp; Learning · University of Illinois Urbana-Champaign</p><p>My work focuses on responsible generative AI integration in higher education, faculty development, instructional innovation, and institutional strategy. I collaborate with colleagues across campus to explore emerging technologies, develop learning resources, and support practical applications in teaching and learning.</p><p>This journal is an evolving record of that work: a place to document progress, reconnect with resources I have created, follow projects over time, and reflect on contributions and outcomes. It is a personal professional record rather than an official university publication or an exhaustive account of my work.</p><div class="profile-links">'+link("projects/index.html","Explore projects")+' · '+link("artifacts/index.html","Find artifacts") +'</div></section>'
    home='<div id="journal-default"><span id="journal"></span>'
    if recent:
        d,s=recent[0]
        home+='<section id="'+esc(d)+'" class="latest"><p class="eyebrow">LATEST WEEK · '+d+'</p><h2>'+link("journal/"+d+".html",title(s))+'</h2>'+journal_html(d,s)+'</section>'
    home+='<section class="featured-projects"><h2>Featured initiatives</h2><div class="cards">'+''.join(card(link("projects/"+p["id"]+".html",p["name"]),"<p>"+esc(p["category"])+"</p>") for p in projects if p.get("display")=="featured")+'</div></section>'
    home+='<h2>Earlier entries</h2>'+''.join('<p id="'+esc(d)+'">'+link("journal/"+d+".html",title(s))+'</p>' for d,s in recent[1:])
    home+='<p>'+link("archive/index.html","Browse all years")+'</p>'
    home+="</div>"+profile
    years=sorted(set(d[:4] for d in weeks)|{p.stem for p in (ROOT/"archive").glob("????.md")},reverse=True)
    page("archive/index.html","Annual archives","".join('<p>'+link(y+".html",y)+'</p>' for y in years),1)
    for y in years:
        p=ROOT/"archive"/(y+".md")
        body='<h2>Weekly entries</h2>'+''.join('<p>'+link("../journal/"+d+".html",title(s))+'</p>' for d,s in recent if d.startswith(y))
        if p.exists(): body+='<h2>Historical retrospective</h2>'+render("\n".join(read(p).splitlines()[1:]))
        page("archive/"+y+".html",y+" archive",body,1)
    def belongs(a,pid): return a.get("project_id")==pid or pid in a.get("related_project_ids",[])
    def project_resources(pid): return [a for a in approved_artifacts.values() if belongs(a,pid)]
    def project_resource_list(pid):
        rows=project_resources(pid)
        return '<h2>Related artifacts ('+str(len(rows))+')</h2>'+(''.join('<details class="artifact-group"><summary>'+esc(kind)+' · '+str(len(items))+' resources</summary><ul>'+''.join('<li>'+link("../artifacts/index.html#artifact-"+hashlib.sha256(a["id"].encode()).hexdigest()[:16],a["title"])+'</li>' for a in sorted(items,key=lambda a:a["title"]))+'</ul></details>' for kind,items in sorted({k:[a for a in rows if a["type"]==k] for k in {a["type"] for a in rows}}.items())) or '<p>No classified artifacts yet.</p>')
    projectcards=[]
    for p in sorted(projects,key=lambda p:({"featured":0,"standard":1,"archived":2}.get(p.get("display","standard"),1),p["name"])):
        rows=[a for a in activities if a["project_id"]==p["id"]]
        timeline="".join('<p><span class="meta">'+esc(a["journal_date"])+'</span> '+link("../journal/"+a["journal_date"]+".html",a["section"])+'</p>' for a in sorted(rows,key=lambda a:a["journal_date"],reverse=True))
        page("projects/"+p["id"]+".html",p["name"],'<p class="meta">'+esc(p["category"])+' · '+esc(p["status"])+'</p>'+''.join('<h2>'+label+'</h2><p>'+esc(p[key])+'</p>' for key,label in [("objective","Purpose and objectives"),("progress","Progress to date"),("next_steps","Next steps")] if p.get(key))+'<h2>Documented activity</h2>'+(timeline or '<p>No linked activities yet.</p>')+project_resource_list(p['id'])+'<p class="note">Classifications are provisional.</p>',1)
        projectcards.append(card(link(p["id"]+".html",p["name"]),'<p>'+esc(p["category"])+'</p><p class="meta">'+str(len(rows))+' linked activities · '+str(len(project_resources(p['id'])))+' artifacts · '+esc(p["status"])+'</p>',p["category"],p["name"]+" "+p["category"]).replace('<article class="item"','<article data-display="'+esc(p.get("display","standard"))+'" class="item"',1))
    shutil.copyfile(ROOT/"v2/project-editor.js",out/"project-editor.js")
    project_editor='<section id="project-management" hidden></section><script type="application/json" id="project-data">'+json.dumps(projects,ensure_ascii=False).replace("<",chr(92)+"u003c")+'</script><script src="../project-editor.js" defer></script>'
    page("projects/index.html","Projects",'<p>Project timelines derived from weekly entries. '+str(sum(a["project_id"] is None for a in activities))+' activities await classification.</p>'+controls("Category",[p["category"] for p in projects])+'<div class="cards">'+''.join(projectcards)+'</div>'+project_editor,1)
    visible=[a for a in artifacts if a.get("visibility")=="public" and a.get("review_status")=="approved"]
    if args.review: visible += [a for a in artifacts if a.get("visibility")=="public-source-unreviewed"]
    visible=[a for a in visible if a.get("display")!="hidden" and (a.get("project_id") is None or a["project_id"] in {p["id"] for p in projects})]
    visible.sort(key=lambda a:({"featured":0,"standard":1,"archived":2}.get(a.get("display","standard"),1),a["title"]))
    import hashlib
    def artifact_anchor(a): return "artifact-"+hashlib.sha256(a["id"].encode()).hexdigest()[:16]
    capture_dir=ROOT/"v2-captures"
    captures=json.loads((capture_dir/"results.json").read_text()) if (capture_dir/"results.json").exists() else {}
    grouping=json.loads((DATA/"groups.json").read_text())
    groups={g["id"]:g for g in grouping["groups"]}
    assert all(a.get("group_id") is None or a["group_id"] in groups for a in artifacts), "Invalid collection reference"
    possible_versions={aid for family in grouping["possible_version_families"] for aid in family["artifact_ids"]}
    cards_by_group={}
    for a in visible:
        image='<div class="placeholder">'+esc(a["type"] if a.get("preview_type")=="text" else "Preview not captured")+'</div>'
        # Do not load remote thumbnails or expose unverified destinations.
        dest=link(a["live_url"],"Open artifact") if a.get("live_url") and a.get("url_status")=="verified" else '<span class="meta">Destination not verified</span>'
        capture=captures.get(a["id"],{})
        name=capture.get("thumbnail")
        if (args.review or (a.get("visibility")=="public" and a.get("review_status")=="approved")) and capture.get("status")=="reachable" and name and re.fullmatch(r"[a-f0-9]{16}\.jpg",name) and (capture_dir/name).is_file():
            (out/"thumbnails").mkdir(exist_ok=True)
            shutil.copyfile(capture_dir/name,out/"thumbnails"/name)
            image='<img class="artifact-preview" loading="lazy" src="../thumbnails/'+esc(name)+'" alt="'+esc(a["title"])+' screenshot">'
            if capture.get("url")==a.get("candidate_url"):
                dest=link(capture["url"],"Open artifact")+'<p class="meta">'+("Screenshot pilot; functionality and publication approval pending." if args.review else " ")+'</p>'
        gid=a.get("group_id") or "ungrouped"
        groupname=groups.get(gid,{}).get("name","Unclassified artifacts")
        flag='<p class="meta">Possible related version — comparison pending</p>' if a["id"] in possible_versions else ""
        cards_by_group.setdefault(gid,[]).append(card(esc(a["title"]),image+flag+'<p class="meta">'+esc(a["collection"])+' · '+esc(a["type"])+'</p>'+('<p>'+esc(a["description"])+'</p>' if a.get("description") else "")+dest,groupname," ".join([a["title"],groupname,a["collection"],a.get("description") or ""]+a.get("tags",[]))).replace('<article class="item"','<article id="'+artifact_anchor(a)+'" data-display="'+esc(a.get("display","standard"))+'" data-kind="'+esc(a["type"])+'" data-pin-order="'+str(int(a.get("pin_order",0)))+'" class="item"',1))
    group_sections=[]
    for gid,groupcards in sorted(cards_by_group.items(),key=lambda item:(item[0]=="ungrouped",groups.get(item[0],{}).get("name","Unclassified artifacts"))):
        groupname=groups.get(gid,{}).get("name","Unclassified artifacts")
        group_sections.append('<details class="artifact-group"><summary>'+esc(groupname)+' <span class="meta">· '+str(len(groupcards))+' records</span></summary><div class="cards">'+''.join(groupcards)+'</div></details>')
    names=[groups.get(gid,{}).get("name","Unclassified artifacts") for gid in cards_by_group]
    artifact_body=''.join(group_sections)
    # Build a self-contained search index (works when opened from a ZIP).
    from html.parser import HTMLParser
    class Plain(HTMLParser):
        def __init__(self): super().__init__(); self.parts=[]
        def handle_data(self,d): self.parts.append(d)
    def plain(md):
        p=Plain(); p.feed(render(md)); return " ".join(" ".join(p.parts).split())
    def sections(s):
        chunks=re.split(r"^## (.+)$",s,flags=re.M)
        return [(chunks[i],chunks[i+1]) for i in range(1,len(chunks),2)]
    index=[]
    for d,s in weeks.items():
        matches=[a for a in activities if a["journal_date"]==d]
        for heading,content in sections(s):
            a=next((a for a in matches if a["section"]==heading),{})
            index.append({"type":"Journal","title":heading,"year":d[:4],"date":d,"projects":[a["project_id"]] if a.get("project_id") else [],"text":plain(content),"url":"journal/"+d+".html"})
        index.append({"type":"Journal","title":title(s),"year":d[:4],"date":d,"projects":list({a["project_id"] for a in matches if a.get("project_id")}),"text":plain(s.split("\n## ",1)[0]),"url":"journal/"+d+".html"})
    for y in years:
        p=ROOT/"archive"/(y+".md")
        if p.exists():
            for heading,content in sections(read(p)):
                index.append({"type":"Archive","title":heading,"year":y,"projects":[],"text":plain(content),"url":"archive/"+y+".html"})
    for p in projects:
        index.append({"type":"Project","title":p["name"],"year":None,"projects":[p["id"]],"text":p["category"]+" · "+p["status"],"url":"projects/"+p["id"]+".html"})
    for a in visible:
        index.append({"type":"Artifact","collection":a["collection"],"title":a["title"],"year":a["created_date"][:4] if a.get("created_date") else None,"projects":([a["project_id"]] if a.get("project_id") else [])+a.get("related_project_ids",[]),"text":" · ".join([a["collection"],a.get("description") or "Description pending"]+a.get("tags",[])),"url":"artifacts/index.html#"+artifact_anchor(a)})
    payload=json.dumps(index,ensure_ascii=False).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    search_box='<section class="global-search" aria-labelledby="explore-title"><h2 id="explore-title">Find artifacts</h2><label>Search artifacts<input type="search" id="global-query" placeholder="Search titles, descriptions and tags"></label><div class="global-filters"><label>Year<select id="global-year"><option value="">All years</option>'+''.join('<option>'+esc(y)+'</option>' for y in years)+'</select></label><label>Project<select id="global-project"><option value="">All projects</option>'+''.join('<option value="'+esc(p["id"])+'">'+esc(p["name"])+'</option>' for p in projects)+'</select></label><label>Collection<select id="global-collection"><option value="">All collections</option></select></label><label>Format<select id="global-type"><option value="">All formats</option></select></label><button type="button" id="global-reset">Clear filters</button></div><p class="meta">Dates and project associations are shown only when recorded; unknown values are excluded by corresponding filters.</p></section><p id="global-count" aria-live="polite"></p><p id="artifact-empty" hidden>No matching artifacts. Try clearing filters.</p><script type="application/json" id="global-data">'+payload+'</script>'
    shutil.copyfile(ROOT/"v2/global-search.js",out/"global-search.js")
    for record in index:
        record["url"]="../"+record["url"] if not record["url"].startswith("artifacts/") else record["url"].removeprefix("artifacts/")
    payload=json.dumps(index,ensure_ascii=False).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    search_box=search_box.split('<script type="application/json" id="global-data">',1)[0]+'<script type="application/json" id="global-data">'+payload+'</script>'
    shutil.copyfile(ROOT/"v2/curation.js",out/"curation.js")
    shutil.copyfile(ROOT/"v2/curation.css",out/"curation.css")
    page("artifacts/index.html","Artifact library",search_box+'<div id="journal-default">'+artifact_body+'</div><link rel="stylesheet" href="../curation.css"><script src="../curation.js?v=4" defer></script>',1)
    page("index.html","Professional journal",home)
    report_data={"weeks":[{"date":d,"title":title(s)} for d,s in weeks.items()],"projects":projects,"activities":[dict(a,summary=plain(next((content for heading,content in sections(weeks[a["journal_date"]]) if heading==a["section"]),""))) for a in activities],"artifacts":[{"title":a["title"],"description":a.get("description"),"type":a["type"],"date":a.get("created_date"),"projects":([a["project_id"]] if a.get("project_id") else [])+a.get("related_project_ids",[]),"url":"../artifacts/index.html#"+artifact_anchor(a)} for a in visible],"metrics":[m for m in metrics if m.get("visibility")=="public" and m.get("verification_status")=="verified"]}
    payload=json.dumps(report_data,ensure_ascii=False).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    body='<p>Generate a report from documented journal activity. Select a period, project or category, then print or save the result as PDF.</p><div class="report-controls"><label>Period <select id="period"><option value="all">All recorded weeks</option><option value="year">Calendar year</option><option value="quarter">Calendar quarter</option><option value="custom">Custom dates</option></select></label><label>Year <select id="year">'+''.join('<option>'+esc(y)+'</option>' for y in years)+'</select></label><label>Quarter <select id="quarter">'+''.join('<option value="'+str(q)+'">Q'+str(q)+'</option>' for q in range(1,5))+'</select></label><label>From <input type="date" id="from"></label><label>Through <input type="date" id="through"></label><label>Project <select id="project"><option value="">All projects</option>'+''.join('<option value="'+esc(p["id"])+'">'+esc(p["name"])+'</option>' for p in projects)+'<option value="unclassified">Unclassified activities</option></select></label><label>Category <select id="report-category"><option value="">All categories</option>'+''.join('<option>'+esc(c)+'</option>' for c in sorted({p["category"] for p in projects}))+'</select></label><label>Keyword <input type="search" id="report-keyword" placeholder="Activity or project title"></label><label class="check"><input type="checkbox" id="include-activities" checked> Include activity details</label><button id="generate" type="button">Generate report</button><button id="print-report" type="button">Print / save PDF</button></div><section id="report-result" aria-live="polite"></section><script type="application/json" id="report-data">'+payload+'</script><script src="../report.js" defer></script><noscript>Enable JavaScript to generate a report.</noscript>'
    shutil.copyfile(ROOT/"v2/report.js",out/"report.js")
    page("reports/index.html","Generate a report",body,1)
    if args.production: (out/".nojekyll").touch()
    print(json.dumps({"weeks":len(weeks),"years":len(years),"projects":len(projects),"activities":len(activities),"artifact_candidates":len(artifacts),"visible_artifacts":len(visible),"metric_observations":len(metrics),"html_pages":len(list(out.rglob("*.html")))},indent=2))
if __name__=="__main__": main()
