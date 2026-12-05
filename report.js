(async()=>{"use strict";
let data=JSON.parse(document.getElementById("report-data").textContent);
let dataSource="Embedded compatibility snapshot";
try {
 const response=await fetch("../data/journal.json",{cache:"no-cache"});
 if(!response.ok)throw Error("HTTP "+response.status);
 const candidate=await response.json();
 if(candidate.schema_version!==1||!["weeks","projects","activities","artifacts","metrics"].every(k=>Array.isArray(candidate[k])))throw Error("Invalid journal dataset");
 data=candidate;dataSource="Central journal dataset";
} catch(error){console.warn("Journal data fallback:",error)}

const $=id=>document.getElementById(id);
const projects=new Map(data.projects.map(p=>[p.id,p]));
const el=(tag,text,cls)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e};
const projectSelect=$("project"),categorySelect=$("report-category");projectSelect.replaceChildren(new Option("All projects",""));for(const p of data.projects.filter(p=>p.display!=="hidden"))projectSelect.add(new Option(p.name,p.id));projectSelect.add(new Option("Unclassified activities","unclassified"));categorySelect.replaceChildren(new Option("All categories",""));for(const c of [...new Set(data.projects.map(p=>p.category))].sort())categorySelect.add(new Option(c,c));
function dates(){const mode=$("period").value,y=$("year").value,q=Number($("quarter").value);if(mode==="all")return ["",""];if(mode==="custom")return [$("from").value,$("through").value];if(mode==="year")return [y+"-01-01",y+"-12-31"];const m=(q-1)*3+1;return [y+"-"+String(m).padStart(2,"0")+"-01",y+"-"+String(m+2).padStart(2,"0")+"-"+String(new Date(Date.UTC(Number(y),m+2,0)).getUTCDate()).padStart(2,"0")]}
function generate(){
const [start,end]=dates(),project=$("project").value,category=$("report-category").value,words=$("report-keyword").value.toLowerCase().trim().split(/\s+/).filter(Boolean);
const r=$("report-result");r.replaceChildren();
if(start&&end&&start>end){r.append(el("p","The start date must precede the end date.","note"));return}
const inPeriod=d=>(!start||d>=start)&&(!end||d<=end);
const rows=data.activities.filter(a=>{const p=projects.get(a.project_id);return inPeriod(a.journal_date)&&(!project||(project==="unclassified"?!a.project_id:a.project_id===project))&&(!category||p?.category===category)&&words.every(w=>[a.section,a.summary,p?.name,p?.category].join(" ").toLowerCase().includes(w))});
const restricted=!!(project||category||words.length);
const matched=new Set(rows.map(a=>a.journal_date));
const weeks=data.weeks.filter(w=>inPeriod(w.date)&&(!restricted||matched.has(w.date)));
const distinct=new Set(rows.map(a=>a.project_id).filter(Boolean));
r.append(el("h2","Professional contribution report"),el("p",(start||"Earliest record")+" through "+(end||"Latest record"),"meta"),el("p",["Project: "+(project==="unclassified"?"Unclassified":projects.get(project)?.name||"All"),"Category: "+(category||"All"),"Keyword: "+($("report-keyword").value||"None")].join(" · "),"meta"));
const cards=el("div",undefined,"cards");for(const [label,n] of [["Documented weeks",weeks.length],["Indexed activities",rows.length],["Represented projects",distinct.size],["Unclassified activities",rows.filter(a=>!a.project_id).length]]){const card=el("article",undefined,"item");card.append(el("h3",label),el("p",String(n),"number"));cards.append(card)}r.append(cards,el("p","Data source: "+dataSource,"meta"),el("p","These are documentation counts, not measures of individual productivity or demonstrated impact. Week-ending dates determine period membership. Historical annual retrospectives are not included in the counts.","note"));
r.append(el("h3","Executive overview"));
r.append(el("p","This report documents professional work in responsible generative AI integration, faculty development, instructional innovation and institutional collaboration at the University of Illinois Urbana-Champaign. The selected reporting period is based on recorded journal activity; artifact creation dates are treated separately from reporting dates."));
const selectedProjects=project&&project!=="unclassified"?[project]:[...distinct];
const coverage=(data.artifacts||[]).filter(a=>selectedProjects.some(id=>a.projects.includes(id)));
const dated=coverage.filter(a=>a.date&&inPeriod(a.date));
const undated=coverage.filter(a=>!a.date);
r.append(el("h3","Reporting coverage"),el("p",rows.length+" indexed activities match this selection, spanning "+weeks.length+" documented weeks. "+rows.filter(a=>!a.project_id).length+" matching activities have no project classification. The selected projects have "+dated.length+" associated resources with recorded dates in this period and "+undated.length+" undated associated resources. Undated resources provide context only and cannot establish completion within the selected period."));
if(!rows.length)r.append(el("p","No indexed journal activity matches this selection. Any cumulative project context below should not be interpreted as work performed during the selected period.","note"));

for(const id of selectedProjects){const p=projects.get(id);if(!p)continue;const items=rows.filter(a=>a.project_id===id);r.append(el("h3",p.name));if(p.objective)r.append(el("p",p.objective));if(items.length){for(const a of items){const para=el("p",a.summary||a.section);r.append(para)}}else r.append(el("p","No dated journal activity matches this selection."));if(p.progress)r.append(el("p","Cumulative context (not limited to the selected period): "+p.progress));if(p.next_steps)r.append(el("p","Next steps: "+p.next_steps));const evidence=(data.artifacts||[]).filter(a=>a.projects.includes(id)&&(!a.date||inPeriod(a.date)));if(evidence.length){r.append(el("h4","Selected supporting resources"));const preferred=evidence.filter(a=>a.type!=="HTML").concat(evidence.filter(a=>a.type==="HTML"));for(const a of preferred.slice(0,5)){const line=el("p"),link=el("a",a.title);link.href=/^https?:\/\//i.test(a.destination||"")?a.destination:a.url;line.append(link,document.createTextNode(a.description?" — "+a.description:""));r.append(line)}r.append(el("p",evidence.length+" linked resources in this selection, including undated resources for context; these are not counts of work completed during the period.","meta"))}}
r.append(el("h3","Project breakdown"));const list=el("ul");for(const id of [...distinct].sort((a,b)=>projects.get(a).name.localeCompare(projects.get(b).name)))list.append(el("li",projects.get(id).name+": "+rows.filter(a=>a.project_id===id).length));const unc=rows.filter(a=>!a.project_id).length;if(unc)list.append(el("li","Unclassified: "+unc));r.append(list);
r.append(el("h3","Reach and impact"),el("p","Documented activities and resources demonstrate scope, not measured impact. Verified outcome measures are reported only when available; missing evidence is not zero."));
if(unc){r.append(el("h3","Activities awaiting project classification"));for(const a of rows.filter(a=>!a.project_id)){const line=el("p");const link=el("a",a.section);link.href="../journal/"+a.journal_date+".html";line.append(link,document.createTextNode(" — "+(a.summary||"No narrative recorded.")));r.append(line)}}
if($("include-activities").checked){r.append(el("h3","Documented activities"));for(const a of rows){const p=el("p");const link=el("a",a.section);link.href="../journal/"+a.journal_date+".html";p.append(el("span",a.journal_date+" · ","meta"),link);r.append(p)}if(!rows.length)r.append(el("p","No matching activities."))}
r.append(el("h3","Source journal entries"));for(const w of weeks){const p=el("p"),a=el("a",w.title);a.href="../journal/"+w.date+".html";p.append(a);r.append(p)}
}
function sync(){const mode=$("period").value;for(const id of ["year","quarter","from","through"]){const on=id==="year"?(mode==="year"||mode==="quarter"):id==="quarter"?mode==="quarter":mode==="custom";$(id).disabled=!on;$(id).closest("label").hidden=!on}}
$("period").addEventListener("change",sync);$("generate").addEventListener("click",generate);$("print-report").addEventListener("click",()=>{generate();window.print()});const requestedProject=new URLSearchParams(location.search).get("project");if(requestedProject&&projects.has(requestedProject))$("project").value=requestedProject;sync();generate();
})();