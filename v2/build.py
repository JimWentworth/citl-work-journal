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
    ap.add_argument("--review",action="store_true",help="Include public-source unreviewed candidates in a local review build")
    args=ap.parse_args()
    out=Path(args.output).resolve()
    if out==ROOT or ROOT not in out.parents or out.name not in ("v2-preview","v2-review"):
        raise ValueError("Use an isolated v2-preview or v2-review directory inside the repository")
    projects=load("projects","projects"); activities=load("activities","activities")
    artifacts=load("artifacts","artifacts"); metrics=load("metrics","observations")
    for rows in (projects,activities,artifacts,metrics):
        ids=[r["id"] for r in rows]
        assert len(ids)==len(set(ids)), "Duplicate ID"
    pids={p["id"] for p in projects}
    for r in activities+artifacts+metrics:
        assert r.get("project_id") is None or r["project_id"] in pids, "Invalid project reference"
    weeks={p.stem:read(p) for p in sorted((ROOT/"journal").glob("????-??-??.md"),reverse=True)}
    for d in weeks: date.fromisoformat(d)
    for a in activities:
        assert a["journal_date"] in weeks and ("## "+a["section"]) in weeks[a["journal_date"]].splitlines(), "Missing source section"
    if out.exists(): shutil.rmtree(out)
    out.mkdir()
    shutil.copyfile(ROOT/"v2/site.css",out/"site.css")
    shutil.copyfile(ROOT/"v2/search.js",out/"search.js")
    def page(path,heading,body,depth=0):
        prefix="../"*depth
        nav="".join(link(prefix+u,t) for u,t in [("index.html","Journal"),("projects/index.html","Projects"),("artifacts/index.html","Artifacts"),("reports/index.html","Reports"),("archive/index.html","Archive")])
        p=out/path; p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+esc(heading)+' | Professional knowledge repository</title><link rel="stylesheet" href="'+prefix+'site.css"></head><body><header><div class="shell"><p class="eyebrow">AI STRATEGIST · DEVELOPMENT PREVIEW</p><a class="brand" href="'+prefix+'index.html">Weekly Journal</a><nav aria-label="Main navigation">'+nav+'</nav></div></header><main class="shell"><h1>'+esc(heading)+'</h1>'+body+'</main><footer class="shell">Personal professional record · Development preview · Not an official university publication</footer><script src="'+prefix+'search.js"></script></body></html>',encoding="utf-8")
    def controls(label,options):
        return '<div class="filters"><label>Search <input type="search" id="query" placeholder="Search titles and descriptions"></label><label>'+esc(label)+' <select id="category"><option value="">All</option>'+''.join('<option>'+esc(o)+'</option>' for o in sorted(set(options)))+'</select></label><p id="count" aria-live="polite"></p></div>'
    def card(heading,body,category="",search=""):
        return '<article class="item" data-category="'+esc(category)+'" data-search="'+esc(search)+'"><h2>'+heading+'</h2>'+body+'</article>'
    for d,s in weeks.items():
        page("journal/"+d+".html",title(s),render("\n".join(s.splitlines()[1:])),1)
    recent=list(weeks.items())
    home='<section class="profile"><p class="eyebrow">About me</p><h2>Jim Wentworth</h2><p class="role">Associate Director, AI Strategist · Center for Innovation in Teaching &amp; Learning · University of Illinois Urbana-Champaign</p><p>My work focuses on responsible generative AI integration in higher education, faculty development, instructional innovation, and institutional strategy. I collaborate with colleagues across campus to explore emerging technologies, develop learning resources, and support practical applications in teaching and learning.</p><p>This journal is an evolving record of that work: a place to document progress, reconnect with resources I have created, follow projects over time, and reflect on contributions and outcomes. It is a personal professional record rather than an official university publication or an exhaustive account of my work.</p><div class="profile-links">'+link("projects/index.html","Explore projects")+' · '+link("artifacts/index.html","Find artifacts")+' · '+link("reports/index.html","Generate a report")+'</div></section>'
    if recent:
        d,s=recent[0]
        home+='<section class="latest"><p class="eyebrow">LATEST WEEK · '+d+'</p><h2>'+link("journal/"+d+".html",title(s))+'</h2>'+render("\n".join(s.splitlines()[1:]))+'</section>'
    home+='<h2>Earlier entries</h2>'+''.join('<p>'+link("journal/"+d+".html",title(s))+'</p>' for d,s in recent[1:6])
    home+='<p>'+link("archive/index.html","Browse all years")+'</p>'
    page("index.html","Professional journal",home)
    years=sorted(set(d[:4] for d in weeks)|{p.stem for p in (ROOT/"archive").glob("????.md")},reverse=True)
    page("archive/index.html","Annual archives","".join('<p>'+link(y+".html",y)+'</p>' for y in years),1)
    for y in years:
        p=ROOT/"archive"/(y+".md")
        body='<h2>Weekly entries</h2>'+''.join('<p>'+link("../journal/"+d+".html",title(s))+'</p>' for d,s in recent if d.startswith(y))
        if p.exists(): body+='<h2>Historical retrospective</h2>'+render("\n".join(read(p).splitlines()[1:]))
        page("archive/"+y+".html",y+" archive",body,1)
    projectcards=[]
    for p in projects:
        rows=[a for a in activities if a["project_id"]==p["id"]]
        timeline="".join('<p><span class="meta">'+esc(a["journal_date"])+'</span> '+link("../journal/"+a["journal_date"]+".html",a["section"])+'</p>' for a in sorted(rows,key=lambda a:a["journal_date"],reverse=True))
        page("projects/"+p["id"]+".html",p["name"],'<p class="meta">'+esc(p["category"])+' · '+esc(p["status"])+'</p><h2>Documented activity</h2>'+(timeline or '<p>No linked activities yet.</p>')+'<p class="note">Classifications are provisional.</p>',1)
        projectcards.append(card(link(p["id"]+".html",p["name"]),'<p>'+esc(p["category"])+'</p><p class="meta">'+str(len(rows))+' linked activities · '+esc(p["status"])+'</p>',p["category"],p["name"]+" "+p["category"]))
    page("projects/index.html","Projects",'<p>Project timelines derived from weekly entries. '+str(sum(a["project_id"] is None for a in activities))+' activities await classification.</p>'+controls("Category",[p["category"] for p in projects])+'<div class="cards">'+''.join(projectcards)+'</div>',1)
    visible=[a for a in artifacts if a.get("visibility")=="public" and a.get("review_status")=="approved"]
    if args.review: visible += [a for a in artifacts if a.get("visibility")=="public-source-unreviewed"]
    cards=[]
    for a in visible:
        image='<div class="placeholder">Preview not captured</div>'
        # Do not load remote thumbnails or expose unverified destinations.
        dest=link(a["live_url"],"Open artifact") if a.get("live_url") and a.get("url_status")=="verified" else '<span class="meta">Destination not verified</span>'
        cards.append(card(esc(a["title"]),image+'<p class="meta">'+esc(a["collection"])+' · '+esc(a["type"])+'</p><p>'+esc(a.get("description") or "Description pending")+'</p>'+dest,a["collection"]," ".join([a["title"],a["collection"],a.get("description") or ""]+a.get("tags",[]))))
    page("artifacts/index.html","Artifact library",'<p>'+str(len(visible))+' visible records. '+('Local review mode: public-source candidates are not publication approvals.' if args.review else 'Only approved records appear here.')+'</p>'+controls("Collection",[a["collection"] for a in visible])+'<div class="cards">'+''.join(cards)+'</div>',1)
    report_data={"weeks":[{"date":d,"title":title(s)} for d,s in weeks.items()],"projects":projects,"activities":activities,"metrics":[m for m in metrics if m.get("visibility")=="public" and m.get("verification_status")=="verified"]}
    payload=json.dumps(report_data,ensure_ascii=False).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    body='<p>Generate a report from documented journal activity. Select a period, project or category, then print or save the result as PDF.</p><div class="report-controls"><label>Period <select id="period"><option value="all">All recorded weeks</option><option value="year">Calendar year</option><option value="quarter">Calendar quarter</option><option value="custom">Custom dates</option></select></label><label>Year <select id="year">'+''.join('<option>'+esc(y)+'</option>' for y in years)+'</select></label><label>Quarter <select id="quarter">'+''.join('<option value="'+str(q)+'">Q'+str(q)+'</option>' for q in range(1,5))+'</select></label><label>From <input type="date" id="from"></label><label>Through <input type="date" id="through"></label><label>Project <select id="project"><option value="">All projects</option>'+''.join('<option value="'+esc(p["id"])+'">'+esc(p["name"])+'</option>' for p in projects)+'<option value="unclassified">Unclassified activities</option></select></label><label>Category <select id="report-category"><option value="">All categories</option>'+''.join('<option>'+esc(c)+'</option>' for c in sorted({p["category"] for p in projects}))+'</select></label><label>Keyword <input type="search" id="report-keyword" placeholder="Activity or project title"></label><label class="check"><input type="checkbox" id="include-activities" checked> Include activity details</label><button id="generate" type="button">Generate report</button><button id="print-report" type="button">Print / save PDF</button></div><section id="report-result" aria-live="polite"></section><script type="application/json" id="report-data">'+payload+'</script><script src="../report.js" defer></script><noscript>Enable JavaScript to generate a report.</noscript>'
    shutil.copyfile(ROOT/"v2/report.js",out/"report.js")
    page("reports/index.html","Generate a report",body,1)
    print(json.dumps({"weeks":len(weeks),"years":len(years),"projects":len(projects),"activities":len(activities),"artifact_candidates":len(artifacts),"visible_artifacts":len(visible),"metric_observations":len(metrics),"html_pages":len(list(out.rglob("*.html")))},indent=2))
if __name__=="__main__": main()
