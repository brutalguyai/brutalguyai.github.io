import { readFileSync } from "fs";
import { createParser } from "./packages/lang-core/src/parser/parser.ts";
import { astToThesysC1Json } from "./benchmarks/thesys-c1-converter.ts";
const schema = JSON.parse(readFileSync("benchmarks/schema.json","utf-8")); const parser = createParser(schema);
const mode=process.argv[2];
if(mode==='ex'){ const ex=JSON.parse(readFileSync("examples.json","utf-8")); const out=ex.map((e:string)=>{const r:any=parser.parse(e); return JSON.stringify(astToThesysC1Json(r.root ?? r))}); console.log(JSON.stringify(out)); }
else { const txt=readFileSync(process.argv[3],"utf-8"); const r:any=parser.parse(txt); console.log(JSON.stringify({keys:Object.keys(r), meta:r.meta, errors:r.errors ?? r.meta?.errors, unresolved: r.meta?.unresolved, root: !!(r.root)})); }
