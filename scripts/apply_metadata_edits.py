"""Validate an explicitly approved metadata-only publication package and produce a candidate registry.
Never commits, uploads, or changes the source registry. Other batch types require separate review.
"""
import argparse, copy, datetime, json, re
from pathlib import Path
from urllib.parse import urlsplit

FIELDS=set("title description type source_platform date collection destination thumbnail thumbnail_status access_status display tags projects".split())
SCHEMA="citl-artifact-edits-v1"
def require(ok,msg):
    if not ok: raise ValueError(msg)
def http(value):
    if not isinstance(value,str) or any(c.isspace() for c in value): return False
    u=urlsplit(value)
    return u.scheme in ("http","https") and bool(u.hostname) and not u.username and not u.password
def apply(registry, package, root):
    require(registry.get("schema_version")==1,"Unsupported registry")
    if package.get("schema")=="citl-publication-review-v1":
        batches=package.get("batches",[])
        require(isinstance(batches,list) and len(batches)==1,"Select only metadata edits; review other batch types separately")
        package=batches[0]
    require(package.get("schema")==SCHEMA,"Unsupported publication schema")
    edits=package.get("edits")
    require(isinstance(edits,list) and bool(edits),"Empty edit package")
    d=copy.deepcopy(registry)
    records={a["id"]:a for a in d["artifacts"]}
    projects={p["id"]:p for p in d["projects"]}
    require(len(records)==len(d["artifacts"]) and len(projects)==len(d["projects"]),"Duplicate registry IDs")
    seen=set()
    for edit in edits:
        ident=edit.get("id")
        require(isinstance(ident,str) and ident in records and ident not in seen,"Unknown or repeated artifact ID")
        seen.add(ident)
        a=records[ident]
        base,changes=edit.get("base"),edit.get("changes")
        require(isinstance(base,dict) and isinstance(changes,dict) and bool(changes) and set(base)==set(changes) and set(changes)<=FIELDS,f"{ident}: invalid patch fields")
        for k,v in changes.items():
            require(a.get(k)==base[k],f"{ident}: stale base for {k}")
            if k in ("projects","tags"):
                require(isinstance(v,list) and all(isinstance(i,str) and i.strip() for i in v) and len(set(v))==len(v),f"{ident}: invalid {k}")
                if k=="projects": require(set(v)<=set(projects),f"{ident}: unknown project")
            elif k in ("date","thumbnail"):
                require(v is None or isinstance(v,str),f"{ident}: invalid {k}")
            else: require(isinstance(v,str),f"{ident}: invalid {k}")
            if k in ("title","type","source_platform"): require(bool(v.strip()),f"{ident}: empty {k}")
            if k=="display": require(v in ("standard","featured","archived","hidden"),f"{ident}: invalid display")
            if k=="date" and v is not None:
                require(bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}",v)),f"{ident}: date must be YYYY-MM-DD")
                datetime.date.fromisoformat(v)
            if k=="destination": require(http(v),f"{ident}: invalid destination")
            if k=="thumbnail" and v is not None:
                require(http(v) or (bool(re.fullmatch(r"\.\./thumbnails/[A-Za-z0-9._-]+",v)) and (root/"artifacts"/v).is_file()),f"{ident}: invalid or missing thumbnail")
        if "destination" in changes and changes["destination"]!=a.get("destination"):
            require(changes.get("access_status")=="Approved public-safe link",f"{ident}: changed destination requires explicit public-safe access status")
            require(not any(x["id"]!=ident and x.get("destination")==changes["destination"] for x in records.values()),f"{ident}: repeated destination")
        if "access_status" in changes:
            require(not re.search(r"\brestricted\b|\bprivate\b|needs sharing review",changes["access_status"],re.I),f"{ident}: unresolved access requires separate private review")
        a.update(copy.deepcopy(changes))
        if "date" in changes:
            a["year"]=a["date"][:4] if a["date"] else None
            a["date_basis"]="Reviewed creation date" if a["date"] else "Original creation date unknown"
        if "thumbnail" in changes and "thumbnail_status" not in changes:
            a["thumbnail_status"]="Reviewed thumbnail link; rendering not independently verified" if a["thumbnail"] else "Preview pending"
        if set(changes)&{"title","description","type","collection","source_platform","tags","date"}:
            a["search_text"]=" · ".join(str(v) for v in [a.get("title"),a.get("description"),a.get("type"),a.get("collection"),a.get("source_platform"),a.get("date")," ".join(a.get("tags",[]))] if v)
        for p in projects.values():
            if ident in p.get("key_artifact_ids",[]):
                require(p["id"] in a.get("projects",[]),f"{ident}: reconcile key-artifact membership separately")
    return d, len(seen)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package",type=Path)
    parser.add_argument("--registry",type=Path,default=Path(__file__).resolve().parents[1]/"data/journal.json")
    parser.add_argument("--output",type=Path)
    parser.add_argument("--approved-public-safe",action="store_true",help="Confirm human review of all metadata, permissions and links")
    args=parser.parse_args()
    require(args.approved_public_safe,"Explicit public-safe approval is required")
    root=Path(__file__).resolve().parents[1]
    if args.output:
        require(not args.output.resolve().is_relative_to(root), "Write candidate outside the checkout; review before committing")
    data,n=apply(json.loads(args.registry.read_text()),json.loads(args.package.read_text()),root)
    print(f"Validated {n} approved artifact edits; {len(data['artifacts'])} records preserved.")
    if args.output:
        with args.output.open("x",encoding="utf-8") as f: json.dump(data,f,ensure_ascii=False,indent=2); f.write("\n")
        print("Candidate written; source registry unchanged.")
    else: print("Dry run; nothing written.")
if __name__=="__main__":
    try: main()
    except (ValueError,TypeError,KeyError,AttributeError,OSError) as e: raise SystemExit(str(e))
