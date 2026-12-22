import fs from "node:fs";
import assert from "node:assert/strict";
import {initializeABAP} from "./.repos/abap-business-documents/node/output/init.mjs";
await initializeABAP();
const classes=abap.Classes;
fs.mkdirSync("results",{recursive:true});
const timings=[];
for(const count of [1,10,30]){
 const invoice=await classes.ZABAPDOC_CL_ADOC_EINV_DEMO.invoice(),d=invoice.get();
 d.number.set("DEMO-42");d.t_allowance_charge.clear();
 const line=d.t_line.array()[0].clone();d.t_line.clear();
 for(let i=1;i<=count;i++){
   const r=line.clone(),v=r.get();
   v.id.set(String(i));v.quantity.set(2);v.net_price.set(123.45);
   d.t_line.append(r);
 }
 const start=performance.now();
 const files=await classes.ZABAPDOC_CL_ADOC_BUSINESS.render({invoice}),f=files.get();
 const ms=performance.now()-start;
 const parsed=(await classes.ZABAPDOC_CL_ADOC_EINV.read({xml:f.xml})).get();
 assert.equal(parsed.t_line.array().length,count);
 const sizes={};
 for(const k of ["xml","pdf","word","html","svg","zpl"]){
   const data=Buffer.from(f[k].get(),["xml","pdf","word"].includes(k)?"hex":"utf8");
   assert.ok(data.length>30);
   sizes[k]=data.length;
   if(count===1)fs.writeFileSync("results/order."+(k==="word"?"docx":k),data);
 }
 if(count===1){
   const api=classes.ZABAPDOC_CL_ADOC_BUSINESS;
   const slip=await api.packing_slip({invoice:f.invoice});
   const bundle=await api.print_set({files});
   fs.writeFileSync("results/packing.pdf",Buffer.from(slip.get(),"hex"));
   fs.writeFileSync("results/print-set.pdf",Buffer.from(bundle.get(),"hex"));
 }
 timings.push({count,ms,sizes});
}
console.table(timings);
fs.writeFileSync("results/benchmark.json",JSON.stringify(timings,null,2));
