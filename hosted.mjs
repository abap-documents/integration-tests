import {chromium} from "./.repos/app-document-studio/web/node_modules/playwright/index.mjs";
import assert from "node:assert/strict";
const browser=await chromium.launch();
const url='https://abap-documents.github.io/';
const context=await browser.newContext({viewport:{width:1600,height:1000}});
const home=await context.newPage();
try{
 await home.goto(url);
 assert.equal(await home.locator('html').getAttribute('lang'),'en');
 assert.doesNotMatch(await home.locator('body').innerText(),/Deutsche Anleitung|Alle Kapitel auf Deutsch|Auftragsbestätigung/);
 assert.equal(await home.locator('#packs h3').first().innerText(),'Quotation');
 await home.selectOption('#packLanguage','de');
 assert.equal(await home.locator('#packs h3').first().innerText(),'Angebot');
 await home.selectOption('#packLanguage','en');
 await home.selectOption('#task','full',{timeout:15000});
 await home.selectOption('#target','-702');
 // the page reads the published manifest, so the check reads the same one
 const manifest=await (await fetch('https://raw.githubusercontent.com/abap-documents/integration-tests/main/releases.json')).json();
 const expected=Object.entries(manifest).filter(([repo,entry])=>repo.startsWith('abap-')&&repo!=='abap-textblocks'&&entry.downport);
 await home.waitForFunction(count=>document.querySelectorAll('#packages a').length===count,expected.length,{timeout:15000});
 const listed=await home.locator('#packages').innerText();
 for(const [repo,entry] of expected)assert.ok(listed.includes(repo+' '+entry.tag+'-702'),repo);
 await home.fill('#search','Word');
 assert.ok(await home.locator('section[aria-labelledby="tools"] li:visible').count()>=1);
 await home.selectOption('#group','sales');
 assert.equal(await home.locator('#packs article').count(),4);
 await home.selectOption('#design','Modern');
 assert.equal(await home.locator('#packs article').count(),1);
 await home.goto(url+'app-document-compare/');
 await home.fill('article:first-child textarea','Amount due 16.05 EUR');
 await home.fill('article:last-child textarea','Amount due 116.05 EUR');
 await home.click('#go');
 await home.waitForSelector('tr[data-changed]');
 assert.match(await home.locator('tbody').innerText(),/Amount due.*Changed/);
 for(const path of ['app-document-archive/','app-document-archive/output-manager/','app-pdf-form-editor/dynamic.html','app-document-studio/flow.html']){
  await home.goto(url+path);
  assert.equal(await home.locator('html').getAttribute('lang'),'en');
  const missing=await home.locator('input,textarea,select').evaluateAll(nodes=>nodes.filter(n=>!n.labels?.length&&!n.ariaLabel).map(n=>n.id));
  assert.deepEqual(missing,[],path);
  assert.equal(await home.locator('h1').count(),1);
  assert.doesNotMatch(await home.locator('body').innerText(),/Deutsche Anleitung|Alle Kapitel auf Deutsch|Auftragsbestätigung/);
 }
 await home.goto(url+'app-branding-editor/');
 await home.selectOption('#name','Industrial');
 assert.equal(await home.inputValue('#primary'),'#303947');
 console.log('installer, gallery and brand OK');
 for(const path of ['docs/deutsch/inhalt.html','docs/deutsch/abap-docx/index.html','docs/get-started/de.html','docs/get-started/business.html','docs/abap-output/']){
 const r=await home.goto(url+path);console.log(path,r.status());assert.equal(r.status(),200);
 }
 {
 const targets=['HTML','Text','Word','Label','Chart','Invoice'];
 for(let i=0;i<targets.length;i+=3)await Promise.all(targets.slice(i,i+3).map(async label=>{
  const page=await context.newPage();
  page.on('pageerror',e=>console.log(label,e.message.slice(0,200)));
  try{
   const r=await page.goto(url+'app-document-studio/?template=quotation-ready');
   await page.waitForSelector('#message option',{state:'attached',timeout:15000});
   assert.equal(await page.locator('#message option').count(),30);
   await page.fill('#number','BRIDGE123');
   await page.fill('#buyer','Bridge Ltd');
   await page.fill('#rows','Pump;2;123.45');
   if(label==='Invoice'){
    await page.selectOption('#kind','INVOICE');
    await page.click('#generate');
    await page.waitForSelector('#files a');
    assert.match(await page.frameLocator('iframe[title="Generated order"]').locator('body').innerText(),/293.81/);
   }
   await page.getByRole('button',{name:label,exact:true}).click();
   await page.waitForURL(/app-(?!document-studio)/,{timeout:15000,waitUntil:'domcontentloaded'});
   await page.waitForFunction(()=>[document.body?.innerText,...Array.from(document.querySelectorAll('input,textarea'),x=>x.value)].join(' ').includes('BRIDGE123'),null,{timeout:75000});
   await page.getByText('Return snapshot to Studio',{exact:true}).click();
   await page.waitForURL(/app-document-studio\/projects/);
   await page.locator('#snapshots option').first().waitFor({state:'attached'});
   assert.equal(await page.inputValue('#number'),'BRIDGE123');
   assert.equal(await page.locator('#snapshots option:checked').innerText(),label);
   assert.ok(Object.keys(JSON.parse(await page.locator('#detail').textContent())).length);
   console.log(label,'verified' ,page.url().split('?')[0]);
  }catch(e){console.log(label,'FAIL',e.message.slice(0,180),await page.locator('body').innerText({timeout:2000}).then(s=>s.slice(0,220)).catch(()=>''));process.exitCode=1}
  finally{await page.close()}
 }));
 }
}finally{await browser.close()}
