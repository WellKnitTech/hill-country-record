import fs from "node:fs"; import path from "node:path";
export default function(){
  const base=path.resolve("data"); const out=[];
  const walk=d=>{ for(const e of fs.readdirSync(d,{withFileTypes:true})){ const p=path.join(d,e.name); if(e.isDirectory()) walk(p); else if(p.includes("/meetings/")&&e.name.endsWith(".json")) out.push(JSON.parse(fs.readFileSync(p,"utf8"))); } };
  walk(base); return out.sort((a,b)=>a.date<b.date?1:-1);
}
