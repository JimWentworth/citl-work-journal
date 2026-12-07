// Capture only explicitly approved, first-party public GitHub Pages websites.
// No credentials, external navigation, cookies from a user session, or private files.
import { chromium } from 'playwright';
import fs from 'node:fs/promises';
import path from 'node:path';
const root=path.resolve(process.argv[2]||'');
const file=path.join(root,'data','journal.json');
const data=JSON.parse(await fs.readFile(file,'utf8'));
const eligible=data.artifacts.filter(a=>a.thumbnail_capture==='approved-public-website'&&!a.thumbnail&&a.attribution_status==='verified'&&a.access_status==='Approved public-safe link'&&a.type==='Website'&&!['hidden','archived'].includes(a.display));
if(!eligible.length){console.log('No approved website preview requests');process.exit(0)}
const browser=await chromium.launch({headless:true});
try{
 for(const a of eligible.slice(0,12)){
  let ctx;
  try{
   const url=new URL(a.destination);
   if(url.protocol!=='https:'||url.hostname!=='jimwentworth.github.io'||url.username||url.password||url.search||url.hash||!/^artifact-[A-Za-z0-9-]+$/.test(a.id))throw Error('Destination not eligible');
   ctx=await browser.newContext({viewport:{width:1280,height:800},deviceScaleFactor:1,serviceWorkers:'block',acceptDownloads:false});
   await ctx.route('**/*',route=>{
    const u=new URL(route.request().url());
    return u.origin===url.origin&&['GET','HEAD'].includes(route.request().method())?route.continue():route.abort();
   });
   const page=await ctx.newPage();
   const response=await page.goto(url.href,{waitUntil:'domcontentloaded',timeout:20000});
   if(!response?.ok()||new URL(page.url()).origin!==url.origin||!new URL(page.url()).pathname.startsWith(url.pathname))throw Error('Public page unavailable or redirected');
   await page.locator('h1').first().waitFor({state:'visible',timeout:8000});
   const heading=(await page.locator('h1').first().innerText()).trim();
   if(!heading||/sign in|log in|access denied|not found|error|permission/i.test(heading))throw Error('No valid public heading');
   if(a.thumbnail_expected_heading&&heading!==a.thumbnail_expected_heading)throw Error('Unexpected landing page heading');
   await page.evaluate(()=>document.fonts.ready);
   const filename=a.id+'.jpg';
   await fs.mkdir(path.join(root,'thumbnails','captured'),{recursive:true});
   await page.screenshot({path:path.join(root,'thumbnails','captured',filename),type:'jpeg',quality:82,animations:'disabled',timeout:12000});
   a.thumbnail='../thumbnails/captured/'+filename;
   a.thumbnail_status='Captured public website screenshot (build-time)';
   a.thumbnail_captured_at=new Date().toISOString();
   console.log('CAPTURED '+a.id);
  }catch(e){
   a.thumbnail_status='Preview capture failed — review required';
   console.log('PREVIEW REVIEW '+a.id+': '+String(e.message).slice(0,150));
  }finally{await ctx?.close()}
 }
}finally{await browser.close()}
await fs.writeFile(file,JSON.stringify(data,null,2)+'\n');
