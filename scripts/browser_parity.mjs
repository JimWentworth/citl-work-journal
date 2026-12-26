import { chromium } from 'playwright';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
const base=process.env.SITE_URL||'http://127.0.0.1:8765/';
const data=JSON.parse(await fs.readFile(process.env.REGISTRY||'data/journal.json','utf8'));
const eligible=data.artifacts.filter(a=>!['hidden','archived'].includes(a.display));
const browser=await chromium.launch({headless:true});
const page=await browser.newPage();
const errors=[];page.on('pageerror',e=>errors.push(e.message));
const sorted=a=>a.slice().sort();
const ids=()=>page.locator('article[id^="artifact-"]:not([hidden])').evaluateAll(els=>els.map(e=>e.id));
async function expectRecords(expected,label){
 await page.waitForFunction(n=>document.getElementById('global-count')?.textContent===n+' matching artifacts',expected.length);
 assert.deepEqual(sorted(await ids()),sorted(expected.map(a=>a.id)),label);
 console.log('PASS '+label+' ('+expected.length+')');
}
async function reset(){await page.locator('#global-reset').click();}
try{
 await page.goto(new URL('artifacts/index.html',base).href);
 await expectRecords(eligible,'initial registry parity and canonical data mode');
 assert.equal(await page.locator('article[id^="artifact-"]').count(),data.artifacts.length);
 assert.equal(await page.locator('#journal-default details[open]').count(),0,'initial groups collapsed');
 const registrationKey=a=>a.registered_at||a.registered_date||a.discovered_date||'';
 const recent=data.artifacts.map((a,i)=>({a,i})).filter(({a})=>a.display==='standard'&&registrationKey(a)).sort((x,y)=>registrationKey(y.a).localeCompare(registrationKey(x.a))||y.i-x.i).slice(0,6).map(({a})=>a.id);
 assert.deepEqual(await page.locator('#recently-registered article[id^="artifact-"]').evaluateAll(els=>els.map(e=>e.id)),recent,'latest six registration tiles');
 const sectionOrder=await page.evaluate(()=>{const recent=document.getElementById('recently-registered'),collections=document.querySelector('.curation-collections'),category=document.querySelector('#journal-default .artifact-group'),featured=document.querySelector('.curation-featured');const before=(a,b)=>!!(a&&b&&(a.compareDocumentPosition(b)&Node.DOCUMENT_POSITION_FOLLOWING));return {recentBeforeCollections:before(recent,collections),collectionsBeforeCategories:before(collections,category),featuredBeforeRecent:before(featured,recent)};});
 assert.deepEqual(sectionOrder,{recentBeforeCollections:true,collectionsBeforeCategories:true,featuredBeforeRecent:true},'artifact library section order');
 console.log('PASS recent tile ordering and section placement');
 assert.match(await page.locator('label').filter({has:page.locator('#global-collection')}).innerText(),/^Category\b/);
 assert.equal(await page.locator('#global-collection option[value=""]').textContent(),'All categories');
 for(const [selector,values,match] of [
 ['#global-platform',[...new Set(eligible.map(a=>a.source_platform).filter(Boolean))],(a,v)=>a.source_platform===v],
 ['#global-project',data.projects.map(p=>p.id),(a,v)=>a.projects.includes(v)],
 ['#global-year',[...new Set(eligible.map(a=>a.year).filter(Boolean).map(String))],(a,v)=>String(a.year)===v],
 ['#global-collection',[...new Set(eligible.map(a=>a.collection).filter(Boolean))],(a,v)=>a.collection===v],
 ['#global-type',[...new Set(eligible.map(a=>a.type).filter(v=>v&&v.length<40))],(a,v)=>a.type===v]
 ]){
 for(const value of values){await reset();await page.locator(selector).selectOption(value);await expectRecords(eligible.filter(a=>match(a,value)),selector+' '+value);}
 }
 const sample=eligible.find(a=>a.source_platform&&a.collection&&a.projects.length&&a.year);
 if(sample){await reset();await page.locator('#global-platform').selectOption(sample.source_platform);await page.locator('#global-collection').selectOption(sample.collection);await page.locator('#global-project').selectOption(sample.projects[0]);await page.locator('#global-year').selectOption(String(sample.year));await expectRecords(eligible.filter(a=>a.source_platform===sample.source_platform&&a.collection===sample.collection&&a.projects.includes(sample.projects[0])&&String(a.year)===String(sample.year)),'combined filters');}
 await reset();await page.locator('#global-query').fill('zzqnonexistentartifactzzq');await expectRecords([],'no search results');assert.equal(await page.locator('#artifact-empty').isVisible(),true);
 await reset();await expectRecords(eligible,'clear filters');
 const target=eligible.find(a=>a.display==='standard');
 if(target){await page.goto(new URL('artifacts/index.html#'+target.id,base).href);await page.locator('#'+target.id).waitFor({state:'visible'});console.log('PASS artifact deep link');}
 for(const route of ['artifacts/gemini-notebooks.html','artifacts/spotify.html','artifacts/presentations.html','projects/index.html','reports/index.html']){
 const response=await page.goto(new URL(route,base).href);assert.ok(response?.ok(),route);assert.ok(await page.locator('h1').count(),route);console.log('PASS page '+route);
 }
 for(const [route,id,expected] of [['reports/index.html','report-data',data],['projects/index.html','project-data',data.projects]]){
 await page.goto(new URL(route,base).href);const actual=JSON.parse(await page.locator('#'+id).textContent());assert.deepEqual(actual,expected,route);console.log('PASS snapshot '+route);
 }

 const conference=data.projects.find(p=>p.id==='aac-u-presentation');
 if(conference?.dashboard_type==='visual'&&conference.session_agenda?.length){
  for(const route of ['projects/aac-u-presentation.html','projects/detail.html?id=aac-u-presentation']){
   const response=await page.goto(new URL(route,base).href);assert.ok(response?.ok(),route);
   await page.locator('.project-conference-cover img').waitFor({state:'visible'});
   await page.waitForFunction(()=>{const i=document.querySelector('.project-conference-cover img');return i?.complete&&i.naturalWidth>0});
   assert.deepEqual(await page.locator('.project-visual-dashboard > .visual-stats strong').allTextContents(),[String(conference.session_agenda.reduce((n,a)=>n+a.minutes,0)),'2',String(conference.learning_outcomes.length),String(conference.deliverables.length)]);
   assert.equal(await page.locator('.project-agenda-bar > div').count(),conference.session_agenda.length);
   assert.equal(await page.locator('.project-agenda-list li').count(),conference.session_agenda.length);
   assert.ok(await page.getByRole('heading',{name:'Facilitator’s Workshop Kit',exact:true}).isVisible());
   assert.ok(await page.getByRole('heading',{name:'Proposed participant learning outcomes',exact:true}).isVisible());
   assert.ok(await page.getByRole('heading',{name:'Registered artifacts',exact:true}).isVisible());
   assert.ok(await page.getByRole('link',{name:'AAC&U — Faculty Engagement Seminar Proposal',exact:true}).isVisible());
   console.log('PASS complete AAC&U landing page '+route);
  }
 }

 const journal=data.projects.find(p=>p.id==='professional-journal');
 if(journal?.registry_monitor){
  const response=await page.goto(new URL('projects/professional-journal.html',base).href);
  assert.ok(response?.ok());
  await page.getByRole('heading',{name:'Journal at a glance',exact:true}).waitFor();
  for(const title of ['Weekly journal activity','Artifact registration over time','Inventory growth since initial baseline','Registry coverage and quality'])assert.ok(await page.getByRole('heading',{name:title,exact:true}).isVisible(),title);
  const panel=page.locator('.project-visual-panel').filter({has:page.getByRole('heading',{name:'Journal at a glance',exact:true})});
  assert.deepEqual(await panel.locator('.project-metric strong').allTextContents(),[String(data.artifacts.length),String(data.weeks.length),String(data.activities.length),String(data.projects.filter(p=>p.record_kind!=='collection'&&!['hidden','archived'].includes(p.display)).length)]);
  assert.equal(await page.locator('.journal-quality-row').count(),5);
  console.log('PASS Weekly Journal dynamic registry dashboard');
 }
 // Verify the approved weekly narrative on both generated journal routes.
 const latest=data.weeks.slice().sort((a,b)=>b.date.localeCompare(a.date))[0];
 if(latest?.publication_sections?.length){
  const sections=latest.publication_sections;
  const expectedLinks=sections.flatMap(s=>[...s.markdown.matchAll(/\]\((https?:\/\/[^)]+)\)/g)].map(m=>m[1]));
  for(const route of ['index.html','journal/'+latest.date+'.html']){
   const response=await page.goto(new URL(route,base).href);assert.ok(response?.ok(),route);
   const scope=page.locator(route==='index.html'?'[id="'+latest.date+'"]':'main');
   assert.deepEqual(await scope.locator('.journal-section > h2').allTextContents(),sections.map(s=>s.heading));
   assert.deepEqual(await scope.locator('.journal-section a[href^="http"]').evaluateAll(els=>els.map(e=>e.getAttribute('href'))),expectedLinks);
   const details=scope.locator('details.journal-more');
   assert.equal(await scope.locator('details.journal-more[open]').count(),0);
   for(const item of await details.all()){
    await item.locator('summary').press('Enter');
    assert.ok(await item.evaluate(e=>e.open),'keyboard opens weekly details');
    await item.locator('summary').press('Enter');
    assert.ok(!await item.evaluate(e=>e.open),'keyboard closes weekly details');
   }
   const previewImages=scope.locator('.journal-thumb img');
   for(const img of await previewImages.all()){
    await img.scrollIntoViewIfNeeded();
    await img.evaluate(e=>e.decode());
    assert.ok(await img.evaluate(e=>e.naturalWidth>0),'weekly artifact preview loads');
   }
   console.log('PASS approved weekly headings, links, keyboard controls and previews '+route);
  }
  const archive=await page.goto(new URL('archive/'+latest.date.slice(0,4)+'.html',base).href);assert.ok(archive?.ok());
  assert.ok(await page.locator('a[href="../journal/'+latest.date+'.html"]').isVisible(),'annual archive links latest week');
 }
 const reviewSample=data.artifacts.find(a=>a.title&&a.display==='standard'&&(!a.projects||!a.projects.length));
 if(reviewSample){
  await page.goto(new URL('artifacts/quality.html',base).href);
  await page.waitForFunction(n=>document.getElementById('quality-status')?.textContent.includes(n+' artifacts'),data.artifacts.length);
  await page.locator('#quality-search').fill(reviewSample.id);
  await page.locator('#quality-rows').getByRole('link',{name:'Edit metadata',exact:true}).click();
  await page.locator('#edit-form').waitFor({state:'visible'});
  await page.locator('#edit-form').getByLabel('description',{exact:true}).fill('Synthetic browser test only');
  await page.getByRole('button',{name:'Save metadata draft',exact:true}).click();
  await page.waitForFunction(()=>document.getElementById('edit-status').textContent.includes('saved locally'));
  const patch=await page.evaluate(id=>JSON.parse(localStorage.getItem('citl-artifact-edits-v1'))[id],reviewSample.id);
  assert.equal(patch.changes.description,'Synthetic browser test only');
  assert.equal(patch.base.description,reviewSample.description??null);
  await page.locator('#edit-search').fill(reviewSample.id);
  await page.locator('#edit-select-page').click();
  const project=data.projects.find(p=>p.record_kind!=='collection');
  await page.locator('#edit-bulk select[name="project"]').selectOption(project.id);
  await page.getByRole('button',{name:'Preview bulk changes',exact:true}).click();
  await page.getByRole('button',{name:'Save bulk drafts',exact:true}).click();
  const bulk=await page.evaluate(id=>JSON.parse(localStorage.getItem('citl-artifact-edits-v1'))[id],reviewSample.id);
  assert.ok(bulk.changes.projects.includes(project.id));
  await page.goto(new URL('capture/review.html',base).href);
  await page.getByRole('heading',{name:'Artifact metadata edits (1)',exact:true}).waitFor();
  await page.getByRole('checkbox',{name:reviewSample.title,exact:true}).check();
  const download=page.waitForEvent('download');
  await page.getByRole('button',{name:'Export selected changes',exact:true}).click();
  const exported=await download;const payload=JSON.parse(await fs.readFile(await exported.path(),'utf8'));
  assert.equal(payload.batches[0].schema,'citl-artifact-edits-v1');
  assert.equal(payload.batches[0].edits[0].id,reviewSample.id);
  await page.evaluate(()=>localStorage.removeItem('citl-artifact-edits-v1'));
  console.log('PASS data quality, individual edit, bulk classification and review export');
 }
 assert.deepEqual(errors,[],'uncaught browser errors');
 console.log('Browser parity tests passed.');
}finally{await browser.close();}
