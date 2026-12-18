"""Read-only registry integrity checks. Run from any working directory."""
import json
from pathlib import Path
from collections import Counter
from urllib.parse import urlsplit
import re
d = json.loads((Path(__file__).resolve().parents[1] / "data/journal.json").read_text())
errors, warnings = [], []
tables = ("weeks","projects","activities","artifacts","metrics")
if d.get("schema_version") != 1 or any(not isinstance(d.get(t), list) for t in tables):
    raise SystemExit("Invalid registry schema")
ids = {}
for t in tables:
    field = "date" if t == "weeks" else "id"
    values = [x.get(field) for x in d[t]]
    if any(not isinstance(v,str) or not v for v in values):
        errors.append(f"{t}: missing identifier")
    for v,n in Counter(v for v in values if isinstance(v,str)).items():
        if n > 1: errors.append(f"{t}: duplicate identifier {v}")
    ids[t] = set(v for v in values if isinstance(v,str))
def ref(value, table, label):
    if value not in (None,"") and value not in ids[table]:
        errors.append(f"{label}: missing {table} reference {value}")
for w in d["weeks"]:
    for section in w.get("publication_sections",[]):
        if not section.get("heading") or not section.get("markdown"):
            errors.append(f"{w['date']}: missing approved publication section content")
        for aid in section.get("artifact_ids",[]): ref(aid,"artifacts",w["date"])
for p in d["projects"]:
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*",p["id"]) or p["id"] in ("index","detail"):
        errors.append(f"Invalid project route {p['id']}")
    for aid in p.get("key_artifact_ids",[]): ref(aid,"artifacts",p["id"])
for a in d["activities"]:
    ref(a.get("project_id"),"projects",a["id"])
    ref(a.get("journal_date"),"weeks",a["id"])
    if not a.get("journal_date"): errors.append(f"{a['id']}: missing journal date")
    for aid in a.get("artifact_ids",[]): ref(aid,"artifacts",a["id"])
destinations = Counter()
for a in d["artifacts"]:
    for pid in a.get("projects",[]): ref(pid,"projects",a["id"])
    if a.get("display") not in ("standard","featured","archived","hidden"):
        errors.append(f"{a['id']}: invalid display")
    u=a.get("destination","")
    if not isinstance(u,str) or urlsplit(u).scheme not in ("http","https") or not urlsplit(u).netloc:
        warnings.append(f"{a['id']}: review destination")
    elif u: destinations[u]+=1
    if a.get("date") and a.get("year") and str(a["date"])[:4]!=str(a["year"]):
        warnings.append(f"{a['id']}: date/year mismatch")
for m in d["metrics"]:
    ref(m.get("project_id"),"projects",m["id"])
    ref(m.get("source_artifact_id"),"artifacts",m["id"])
    ref(m.get("source_activity_id"),"activities",m["id"])
for u,n in destinations.items():
    if n>1: warnings.append(f"Repeated destination ({n} records): {u}")
print("Inventory:", {t:len(d[t]) for t in tables})
print("Missing creation year:",sum(not a.get("year") for a in d["artifacts"]))
for msg in warnings: print("WARNING:",msg)
for msg in errors: print("ERROR:",msg)
print(f"{len(errors)} errors; {len(warnings)} warnings")
raise SystemExit(bool(errors))
