// Isolated browser. Only synthetic principals and local WSGI requests.
import {chromium} from "./.repos/app-document-studio/web/node_modules/playwright/index.mjs";
import {spawnSync} from "node:child_process";
import assert from "node:assert/strict";
import {mkdtempSync} from "node:fs";
const temp=mkdtempSync('.repos/team-data-');
const origin="https://studio.example.invalid";
const browser=await chromium.launch();
const context=await browser.newContext();
const page=await context.newPage();
let user="author";
const script=String.raw`
import json,sys,io
from store import workspace
who,db,method,origin=sys.argv[1:]
app=workspace(db,{'author':'editor','other':'reviewer','staff':'reader'},origin)
data=sys.stdin.buffer.read()
env={'REMOTE_USER':who,'REQUEST_METHOD':method,'CONTENT_LENGTH':str(len(data)),'CONTENT_TYPE':'application/json','HTTP_ORIGIN':origin,'HTTP_X_ADOC':'studio','wsgi.input':io.BytesIO(data)}
status=[]
body=app(env,lambda code,h:status.append(int(code[:3])))
print(json.dumps([status[0],body[0].decode()]))
`;
await context.route('**/*',async r=>{
 const req=r.request(),url=new URL(req.url()),name=url.pathname.split('/').pop();
 if(url.origin!==origin)return r.abort();
 if(name==='team-api'){
  const p=spawnSync("python3",["-B","-c",script,user,process.cwd()+"/"+temp+"/orders.db",req.method(),origin],{cwd:".repos/app-document-studio/team",encoding:'utf8',input:req.postData()||''});
  if(p.status)throw Error(p.stderr);
  const [status,body]=JSON.parse(p.stdout);
  console.log(user,req.method(),status);
  return r.fulfill({status,body,contentType:"application/json"});
 }
 if(name==='forms.mjs')return r.fulfill({path:'.repos/templates/forms.mjs',contentType:'text/javascript'});
 if(name==='profile.js')return r.fulfill({path:'.repos/app-branding-editor/web/profile.mjs',contentType:'text/javascript'});
 if(name==='archive.js')return r.fulfill({path:'.repos/app-document-studio/web/node_modules/fflate/esm/browser.js',contentType:'text/javascript'});
 if(name==='catalog.json')return r.fulfill({path:'.repos/templates/messages/catalog.json'});
 if(!['projects.html','projects.js','language.js','tools.css'].includes(name))return r.abort();
 await r.fulfill({path:".repos/app-document-studio/web/tools/"+name});
});
page.setDefaultTimeout(5000);
const click=async (id,status)=>{
 await page.click('#'+id);
 await page.waitForFunction(t=>document.querySelector('#teamStatus').textContent.includes(t),status);
};
try{
 await page.goto(origin+"/app-document-studio/projects.html?template=quotation-ready");
 await click("connect","editor");await click("saveTeam","draft");
 await click("submit","review");
 user="other";await page.reload();await click("connect","reviewer");
 await click("fetch","#2");await click("approve","approved");
 user="staff";await page.reload();await click("connect","reader");await click("fetch","#3");
 assert.ok(await page.isDisabled('#approve'));assert.ok(await page.isDisabled('#saveTeam'));
 console.log("Review cycle OK");
}catch(e){console.error(await page.innerText('#teamStatus'));throw e}finally{await browser.close()}
