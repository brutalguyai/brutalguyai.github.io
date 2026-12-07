import { readFileSync, readdirSync, writeFileSync, mkdirSync } from "fs";
import { createParser } from "./packages/lang-core/src/parser/parser.ts";
import { astToThesysC1Json } from "./benchmarks/thesys-c1-converter.ts";
const schema = JSON.parse(readFileSync("benchmarks/schema.json","utf-8")); const parser = createParser(schema);
const comps = new Set(Object.keys(schema.$defs || {}));
mkdirSync("conv",{recursive:true}); const res:any={};
function countNodes(o:any):number{ if(Array.isArray(o)) return o.reduce((a,x)=>a+countNodes(x),0); if(o&&typeof o==='object'){ return (o.component&&typeof o.component==='string'?1:0)+Object.values(o).reduce((a:any,x:any)=>a+countNodes(x),0);} return 0;}
function badComps(o:any,acc:string[]){ if(Array.isArray(o)) o.forEach(x=>badComps(x,acc)); else if(o&&typeof o==='object'){ if(typeof o.component==='string'&&!comps.has(o.component)) acc.push(o.component); Object.values(o).forEach(x=>badComps(x,acc));} return acc;}
for(const f of readdirSync("out").filter(f=>!f.endsWith('.log.json')).sort()){
  const txt=readFileSync("out/"+f,"utf-8");
  if(f.endsWith('.oui')){ const r:any=parser.parse(txt); const errs=r.meta?.errors||[]; const unres=r.meta?.unresolved||[];
    let c1:any=null; try{ c1=JSON.parse(astToThesysC1Json(r.root)); }catch(e){}
    writeFileSync("conv/"+f+".c1pretty.json",JSON.stringify(c1,null,2)); writeFileSync("conv/"+f+".c1min.json",JSON.stringify(c1));
    res[f]={ok:!!r.root&&errs.length===0, errors:errs.length, errSample: errs.slice(0,2).map((e:any)=>String(e.message||e).slice(0,100)), unresolved:unres.length, nodes:c1?countNodes(c1):0, bad:c1?badComps(c1,[]):[]};
  } else { let j:any=null,err=''; try{ j=JSON.parse(txt.trim().replace(/^```json\s*|```$/g,'')); }catch(e:any){err=e.message.slice(0,80)}
    res[f]={ok:!!j&&!err, err, nodes:j?countNodes(j):0, bad:j?badComps(j,[]):[], indented: /\n\s+"/.test(txt)}; }
}
for(const f of readdirSync("benchmarks/samples").filter(f=>f.endsWith('.c1.json'))){ const j=JSON.parse(readFileSync("benchmarks/samples/"+f,"utf-8")); writeFileSync("conv/sample_"+f.replace('.c1.json','.c1min.json'),JSON.stringify(j)); }
writeFileSync("check.json",JSON.stringify(res,null,1));
for(const [k,v] of Object.entries(res)) console.log(k,JSON.stringify(v));
