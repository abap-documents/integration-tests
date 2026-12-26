import {chromium} from './.repos/app-document-studio/web/node_modules/playwright/index.mjs';
import {unzipSync,strFromU8} from './.repos/app-document-studio/web/node_modules/fflate/esm/index.mjs';
import fs from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const b=await chromium.launch();
const p=await b.newPage();
p.setDefaultTimeout(12000);
p.on('pageerror',console.error);
async function bundle(){
 await p.click('#generate');
 await p.waitForSelector('#bundle a');
 const [file]=await Promise.all([p.waitForEvent('download'),p.click('#bundle a')]);
 const z=unzipSync(fs.readFileSync(await file.path()));
 const manifest=JSON.parse(strFromU8(z['manifest.json']));
 for(const [key,hash] of Object.entries(manifest.files))assert.equal(createHash('sha256').update(z[key]).digest('hex'),hash);
 return z;
}
try{
 await p.goto((process.env.STUDIO||'https://abap-documents.github.io/')+'app-document-studio/projects.html?template=quotation-ready');
 await p.fill('#buyer','Test plant 42');
 await p.fill('#number','REVIEW42');
 await p.fill('[aria-label="Discount / unit 1"]','5');
 const z=await bundle();
 const proof=unzipSync(z['proof.docx'])['word/media/0.jpg'];
 assert(Buffer.from(z['proof.pdf']).includes(proof));
 assert(strFromU8(z['proof.html']).includes(Buffer.from(proof).toString('base64')));
 const doc=strFromU8(unzipSync(z['letter.docx'])['word/document.xml']);
 assert(doc.includes('Test plant 42')&&doc.includes('REVIEW42')&&!doc.includes('{REF}'));
 assert(strFromU8(z['REVIEW42.html']).includes('Quotation total'));
 await p.setInputFiles('#checkCopies',[
  {name:'REVIEW42.html',mimeType:'text/html',buffer:Buffer.from(z['REVIEW42.html'])},
  {name:'letter.docx',mimeType:'application/octet-stream',buffer:Buffer.from('modified')}]);
 await p.waitForFunction(()=>document.querySelector('#report').textContent.includes('Changed'));
 assert.match(await p.textContent('#report'),/OK/);
 const o=JSON.parse(strFromU8(z['order.json']));
 o.snapshots={html_editor:{source:'SPECIAL-MARKER-42 <script>',name:'test'}};
 await p.setInputFiles('#import',{name:'order.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(o))});
 await p.locator('#detail').filter({hasText:'SPECIAL-MARKER-42'}).waitFor();
 await p.selectOption('#apply','html_editor');
 assert(strFromU8((await bundle())['REVIEW42.html']).includes('SPECIAL-MARKER-42 &lt;script&gt;'));
 for(const kind of ['ORDER','DELIVERY','INVOICE','REMINDER','DUNNING']){
  await p.selectOption('#nextKind',kind);await p.fill('#nextNumber',kind+'-42');
  if(kind==='DELIVERY')await p.fill('#portion','1/2');
  await p.click('#follow');
  assert.equal(await p.inputValue('#kind'),kind);
  const a=await bundle();
  if(kind==='DELIVERY')assert(!strFromU8(a['form-en.html']).includes(' EUR'));
  if(kind==='INVOICE')assert(a['INVOICE-42.xml']);
  console.log(kind,strFromU8(a['checks.json']));
 }
 assert.equal(await p.locator('input:not([type=hidden]):visible,select:visible').evaluateAll(nodes=>nodes.filter(n=>!n.labels?.length&&!n.ariaLabel).map(n=>n.id).filter(Boolean).join(',')),'');
}finally{console.log(await p.locator('#status').textContent());await b.close()}
