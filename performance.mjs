import {initializeABAP} from "./.repos/abap-business-documents/node/output/init.mjs";
import fs from 'node:fs';
import assert from 'node:assert/strict';
await initializeABAP();
const C=abap.Classes,api=C.ZABAPDOC_CL_ADOC_BUSINESS,einv=C.ZABAPDOC_CL_ADOC_EINV;
const stats=[];
for(const count of [1,10,30,100,1000,10000]){
 const invoice=await C.ZABAPDOC_CL_ADOC_EINV_DEMO.invoice(),d=invoice.get();
 const first=d.t_line.array()[0].clone();d.t_line.clear();d.t_allowance_charge.clear();
 for(let i=1;i<=count;i++){
   const line=first.clone(),v=line.get();
   v.name.set('Pumpe '+i);v.id.set(String(i));v.quantity.set(1.5);v.net_price.set(10);v.vat_rate.set(i%2?7:19);
   d.t_line.append(line);
 }
 const mode=count>1000?'calculate':'render';
 const samples=[],measurements={};
 let peak=0;
 for(let r=0;r<(count>100?4:8);r++){
  const start=performance.now();
  const result=mode==='render'?await api.render({invoice}):await einv.calculate({invoice});
  const elapsed=performance.now()-start;
  if(r)samples.push(elapsed);
  peak=Math.max(peak,process.memoryUsage().rss);
  const x=mode==='render'?result.get().invoice.get():result.get();
  const due=1605*Math.ceil(count/2)+1785*Math.floor(count/2);
  assert.equal(Math.round(x.totals.get().due.get()*100),due);
  if(mode==='render'&&r===1){
   const f=result.get();
   assert.equal((await api.verify({files:result})).array().length,0);
   for(const k of ['xml','pdf','word','html','svg','zpl']){
    const bytes=Buffer.from(f[k].get(),['xml','pdf','word'].includes(k)?'hex':'utf8');
    measurements[k]=bytes.length;
    fs.writeFileSync('results/lines-'+count+'.'+(k==='word'?'docx':k),bytes);
   }
  }
 }
 samples.sort((a,b)=>a-b);
 stats.push({count,mode,runs:samples.length,median_ms:samples[Math.floor(samples.length/2)],p95_ms:samples[Math.ceil(samples.length*.95)-1],rss_bytes:peak,bytes:measurements});
 console.log(stats.at(-1));
}
fs.writeFileSync('results/performance.json',JSON.stringify(stats,null,2));
