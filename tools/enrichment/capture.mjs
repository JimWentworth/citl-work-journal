import { chromium } from 'playwright';
import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import { fileURLToPath } from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url));
const home=path.join(os.homedir(),'Library','Application Support','CITL Artifact Enrichment');
const profile=path.join(home,'browser'), output=path.join(home,'reviews');
await fs.mkdir(output,{recursive:true,mode:0o700});
const args=process.argv.slice(2);
const login=args.includes('--login');
const context=await chromium.launchPersistentContext(profile,{headless:!login,viewport:{width:1280,height:900},acceptDownloads:false});
try{
 if(login){
  const p=context.pages()[0]||await context.newPage();
  await p.goto('https://claude.ai/');
  const g=await context.newPage();await g.goto('https://notebook.google.com/');
  console.log('Sign in normally to both services, then press Return in this terminal.');
  process.stdin.resume();await new Promise(resolve=>process.stdin.once('data',resolve));process.stdin.pause();
 }else{
  const d=JSON.parse(await fs.readFile(path.join(here,'../../data/journal.json'),'utf8'));
  const claude=d.artifacts.filter(a=>a.collection==='Claude Artifacts').map(a=>({id:a.id,url:a.destination,platform:'Claude'}));
  const notebooks=d.artifacts.filter(a=>a.collection==='Gemini Notebooks').flatMap(a=>(a.source_links||[{url:a.destination}]).map(l=>({id:'notebook-'+l.url.split('/').pop(),url:l.url,platform:'NotebookLM'})));
  const jobs=args.includes('--all')?[...claude,...notebooks]:[claude[0],notebooks[0]].filter(Boolean);
  const run=path.join(output,new Date().toISOString().replace(/[:.]/g,'-'));await fs.mkdir(run,{mode:0o700});
  const report=[];
  for(const job of jobs){
   let page;const result={...job,captured_at:new Date().toISOString(),status:'blocked',review_required:true};
   try{
    const u=new URL(job.url);
    if(u.protocol!=='https:'||!['claude.ai','notebook.google.com','notebooklm.google.com'].includes(u.hostname)||!/\/(?:public\/artifacts|artifact|notebook)\//.test(u.pathname))throw Error('Unsupported artifact URL');
    page=await context.newPage();
    const response=await page.goto(u.href,{waitUntil:'domcontentloaded',timeout:45000});
    await page.waitForTimeout(3500);
    const frames=[];
    for(const frame of page.frames()){
     try{
      const data=await frame.locator('body').evaluate(body=>({text:(body.innerText||'').slice(0,40000),headings:[...body.querySelectorAll('h1,h2,h3')].filter(e=>e.getClientRects().length).map(e=>e.innerText).filter(Boolean).slice(0,30),visibleInputs:[...body.querySelectorAll('input:not([type=password])')].filter(e=>e.getClientRects().length).map(e=>({label:e.getAttribute('aria-label')||e.placeholder||'',value:/title|notebook name/i.test(e.getAttribute('aria-label')||e.placeholder||'')?e.value:undefined})).slice(0,20)}),{timeout:6000});
      frames.push({url:frame.url(),...data});
     }catch(e){frames.push({url:frame.url(),error:String(e.message)})}
    }
    result.final_url=page.url();result.http_status=response?.status();result.page_title=await page.title();result.frames=frames;
    const text=frames.map(f=>f.text||'').join('\n');const final=new URL(page.url());
    const allowed=['claude.ai','notebook.google.com','notebooklm.google.com'].includes(final.hostname);
    const blocked=!allowed||result.http_status>=400||/^(?:sign in|log in|access denied|request access|just a moment|verify you are human)\b/i.test(text.trim())||text.trim().length<40;
    result.status=blocked?'blocked':'captured_unverified';
    result.candidate_titles=[...new Set([result.page_title,...frames.flatMap(f=>f.headings||[]),...frames.flatMap(f=>(f.visibleInputs||[]).map(x=>x.value))].filter(Boolean))].slice(0,20);
    if(allowed&&!blocked){result.screenshot=job.id+'.png';await page.screenshot({path:path.join(run,result.screenshot),timeout:15000});}
   }catch(e){result.status='blocked';result.error=String(e.message)}
   finally{if(page)await page.close().catch(()=>{});}
   report.push(result);console.log(job.platform+': '+result.status);
   await fs.writeFile(path.join(run,'review.json'),JSON.stringify(report,null,2),{mode:0o600});
  }
  console.log('Private review saved to '+run);
 }
}finally{await context.close();}
