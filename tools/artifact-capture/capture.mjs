import { chromium } from 'playwright';
import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import readline from 'node:readline/promises';
import { stdin, stdout } from 'node:process';
const args=process.argv.slice(2);
const input=args.find(a=>!a.startsWith('--'))||'claude-seed.json';
const limitArg=args.find(a=>a.startsWith('--limit='));
const limit=limitArg?Number(limitArg.split('=')[1]):Infinity;
if(!(limit>0)) throw Error('Use a positive --limit number.');
const items=JSON.parse(await fs.readFile(input,'utf8'));
if(!Array.isArray(items)||items.some(x=>!/^artifact-[A-Za-z0-9-]+$/.test(x.id)||!/^https:\/\//.test(x.url)))throw Error('Expected array of valid artifact IDs and HTTPS URLs.');
const out=path.resolve('captures',new Date().toISOString().replace(/[:.]/g,'-'));
await fs.mkdir(path.join(out,'thumbnails'),{recursive:true});
const profile=path.join(os.homedir(),'.citl-artifact-capture','browser-profile');
const rl=readline.createInterface({input:stdin,output:stdout});
const context=await chromium.launchPersistentContext(profile,{headless:false,viewport:{width:1440,height:900}});
const page=context.pages()[0]||await context.newPage();
const records=[];
const write=()=>fs.writeFile(path.join(out,'capture.json'),JSON.stringify({schema:'citl-artifact-capture-v1',records},null,2));
try {
for(const item of items.slice(0,limit)){
 console.log('\nOpening '+item.id+'\n'+item.url);
 const record={id:item.id,source_url:item.url,captured_at:new Date().toISOString(),status:'pending'};
 try {
 const response=await page.goto(item.url,{waitUntil:'domcontentloaded',timeout:45000});
 record.http_status=response?.status()??null;
 }catch(e){record.navigation_error=String(e.message).slice(0,400);}
 const choice=(await rl.question('Sign in if needed, wait for content, close overlays. Choose [Enter] capture / s skip / q quit: ')).trim().toLowerCase();
 if(choice==='q')break;
 if(choice==='s'){record.status='skipped';records.push(record);await write();continue;}
 try{
 record.final_url=page.url();
 record.page_title=await page.title();
 const frames=[];
 for(const frame of page.frames()){
 try{
 const data=await frame.evaluate(()=>({heading:[...document.querySelectorAll('h1,h2')].filter(e=>e.getClientRects().length).map(e=>e.innerText.trim()).filter(Boolean).slice(0,8),text:document.body?.innerText?.trim().slice(0,3500)||''}));
 frames.push({main:frame===page.mainFrame(),...data});
 }catch{}
 }
 record.visible_frames=frames;
 const candidate=frames.filter(f=>!f.main&&f.text.length>30).sort((a,b)=>b.text.length-a.text.length)[0]||frames[0];
 record.suggested_title=candidate?.heading[0]||record.page_title||'';
 record.description_evidence=candidate?.text.slice(0,1600)||'';
 const file=item.id+'.jpg';
 await page.screenshot({path:path.join(out,'thumbnails',file),type:'jpeg',quality:72,fullPage:false});
 record.thumbnail='thumbnails/'+file;
 record.status='captured-needs-review';
 }catch(e){record.status='failed';record.error=String(e.message).slice(0,400);}
 records.push(record);await write();
 console.log('Saved '+record.status+' — '+record.id);
}
}finally{await write();rl.close();await context.close();}
console.log('\nPrivate review package: '+out);
console.log('Review screenshots and JSON before sharing. Nothing has been published.');
