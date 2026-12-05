"""Capture a bounded sample of already-public GenAI pages in an isolated browser.
No login, credentials, interaction, external origins or downloads.
HTTP success and screenshot are evidence of page reachability, not functional validation.
"""
import asyncio, hashlib, json, os
from pathlib import Path
from urllib.parse import urlsplit
from playwright.async_api import async_playwright

ROOT=Path(__file__).resolve().parents[1]
paths=[
"Canvas/canvas-cc-creator.html","Canvas/canvas-cc-packager.html",
"Course-Design/Faculty_AI_Course_Design_Library.html","Course-Design/Blooms-Sorterv1.html",
"Course-Design/workload-calculator.html","H5P-Library/23_concept_map_builder.html",
"H5P-Library/01_mcq_basics.html","H5P-Library/07_prompt_improvement_lab.html",
"Models/model_taxonomy7.html","Models/genai-model-taxonomy.html",
"Prompting/prompt-patterns-flipcards.html","Training/glossary.html"]
records=json.loads((ROOT/"v2/data/artifacts.json").read_text())["artifacts"]
selected=[a for a in records if a.get("visibility") in {"public-source-unreviewed","public"} and a.get("display")!="hidden" and a.get("preview_type")!="text"]
assert len({a["id"] for a in selected})==len(selected)
output=ROOT/"v2-captures"; output.mkdir(exist_ok=True)
def allowed(url):
    u=urlsplit(url)
    return u.scheme=="https" and u.netloc=="jimwentworth.github.io" and any(u.path.startswith("/"+r+"/") for r in ("GenAI","AI-Fluency","CITL","learning-brain","demos","GenAI-Testing"))
async def run():
    manifest=output/"results.json"
    results=json.loads(manifest.read_text()) if manifest.exists() else {}
    async with async_playwright() as p:
        browser=await p.chromium.launch()
        for a in selected:
            url=a["candidate_url"]; key=hashlib.sha256(a["id"].encode()).hexdigest()[:16]
            previous=results.get(a["id"],{})
            if previous.get("url")==url and previous.get("thumbnail")==key+".jpg" and (output/(key+".jpg")).is_file():
                print(a["id"],"cached",flush=True)
                continue
            row={"status":"unreachable","url":url,"thumbnail":None}
            context=await browser.new_context(viewport={"width":1280,"height":720},device_scale_factor=1,accept_downloads=False,service_workers="block")
            async def route(r):
                if r.request.method=="GET" and allowed(r.request.url): await r.continue_()
                else: await r.abort()
            await context.route("**/*",route)
            page=await context.new_page()
            try:
                assert allowed(url)
                response=await page.goto(url,wait_until="domcontentloaded",timeout=20000)
                row["http_status"]=response.status if response else None
                if response and response.ok and allowed(page.url):
                    row["title"]=await page.title()
                    text=await page.locator("body").inner_text(timeout=5000)
                    if len(text.strip())<10 or "404" in row["title"] or "page not found" in row["title"].lower():
                        row["status"]="needs-review"
                    else:
                        row["status"]="reachable"
                        await page.wait_for_timeout(750)
                        name=key+".jpg"
                        await page.screenshot(path=str(output/name),type="jpeg",quality=72,animations="disabled",timeout=10000)
                        row["thumbnail"]=name
            except Exception as exc:
                row["error"]=type(exc).__name__
            finally:
                await context.close()
            results[a["id"]]=row
            print(a["id"],row["status"],bool(row["thumbnail"]),flush=True)
            manifest.write_text(json.dumps(results,indent=2)+"\n")
        await browser.close()
    results={a["id"]:results[a["id"]] for a in selected if a["id"] in results}
    (output/"results.json").write_text(json.dumps(results,indent=2)+"\n")
    print("Captured",sum(bool(r["thumbnail"]) for r in results.values()),"of",len(results))
asyncio.run(run())
