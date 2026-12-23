import fs from 'node:fs';
import {unzipSync} from './.repos/app-document-studio/web/node_modules/fflate/esm/index.mjs';
import {chromium} from "./.repos/app-document-studio/web/node_modules/playwright/index.mjs";
import assert from "node:assert/strict";
const browser=await chromium.launch();
const url=process.env.STUDIO||'https://abap-documents.github.io/';
const context=await browser.newContext({viewport:{width:1600,height:1000}});
const home=await context.newPage();
try{
 if(process.env.STUDIO)await context.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
 {
 const targets=['HTML','Text','Word','Label','Chart','Invoice'];
 for(let i=0;i<targets.length;i+=1)await Promise.all(targets.slice(i,i+1).map(async label=>{
  const page=await context.newPage();
  page.on('pageerror',e=>console.log(label,e.stack?.slice(0,400)));
  try{
   const r=await page.goto(url+'app-document-studio/projects.html?template=quotation-ready');
   await page.waitForSelector('#message option',{state:'attached',timeout:40000});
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
   await page.waitForURL(/app-(?!document-studio)/,{timeout:40000,waitUntil:'domcontentloaded'});
   await page.waitForFunction(()=>[document.body?.innerText,...Array.from(document.querySelectorAll('input,textarea'),x=>x.value)].join(' ').includes('BRIDGE123'),null,{timeout:75000});
   await page.getByText('Return with rendered file',{exact:true}).click();
   await page.waitForURL(/app-document-studio\/projects/,{timeout:40000});
   await page.locator('#snapshots option').first().waitFor({state:'attached'});
   assert.equal(await page.inputValue('#number'),'BRIDGE123');
   assert.equal(await page.locator('#snapshots option:checked').innerText(),label);
   assert.ok(Object.keys(JSON.parse(await page.locator('#detail').textContent())).length);
   const file=await page.locator('#originals').evaluate(n=>n.files[0]?.name);
   assert.equal(file,({HTML:'message.html',Text:'text.html',Word:'document.docx',Invoice:'invoice.xml',Chart:'chart.svg',Label:'label.zpl'})[label]);
   await page.click('#generate');
   const [download]=await Promise.all([page.waitForEvent('download'),page.click('#bundle a')]);
   const archive=unzipSync(fs.readFileSync(await download.path()));
   const body=archive['originals/1-'+file];
   assert(body?.length>10);
   if(label==='Word')assert(unzipSync(body)['word/document.xml']);
   console.log(label,file,body.length);
   console.log(label,'verified' ,page.url().split('?')[0]);
  }catch(e){console.log(label,'FAIL',e.message.slice(0,180),await page.locator('body').innerText({timeout:2000}).then(s=>s.slice(0,220)).catch(()=>''));process.exitCode=1}
  finally{await page.close()}
 }));
 }
}finally{await browser.close()}
