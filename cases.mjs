import {initializeABAP} from "./.repos/abap-business-documents/node/output/init.mjs";
import assert from "node:assert/strict";
await initializeABAP();
const classes=abap.Classes,api=classes.ZABAPDOC_CL_ADOC_BUSINESS;
const str=v=>new abap.types.String().set(v);
for(const [currency,kind,qty,price,expected] of [
 ['EUR','INVOICE',1.5,85,15173],['GBP','CREDIT',2,123.45,29381],
 ['USD','INVOICE',0.001,15,2],['CHF','INVOICE',4,0,0]
]){
 const base=await classes.ZABAPDOC_CL_ADOC_EINV_DEMO.invoice(),inv=base.get();
 inv.t_allowance_charge.clear();inv.currency.set(currency);
 const row=inv.t_line.array()[0].clone(),r=row.get();
 r.name.set('Prüfung & Ventil <B> '+('größer '.repeat(5)).trim());r.description.clear();
 r.quantity.set(qty);r.net_price.set(price);
 inv.t_line.clear();inv.t_line.append(row);
 const doc=await api.from_invoice({invoice:base});doc.get().kind.set(kind);
 const brand=await classes.ZABAPDOC_CL_ADOC_BRAND.theme({name:str('Industrial')});
 const files=await api.compose({doc,base,brand}),set=files.get();
 assert.equal(Math.round(set.invoice.get().totals.get().gross_total.get()*100),expected);
 assert.equal((await api.verify({files})).array().length,0);
 assert.ok(set.html.get().includes('&amp;')&&set.html.get().includes('&lt;B&gt;'));
 set.invoice.get().currency.set('XXX');
 assert.ok((await api.verify({files})).array().some(r=>r.get().code.get()==='CURRENCY'));
 console.log(kind,currency,expected,'OK');
}
