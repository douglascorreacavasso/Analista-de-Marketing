"use strict";
const G=require("./cain24/R17/motores/grafo_aprendizado.js");
let s="";process.stdin.setEncoding("utf8");process.stdin.on("data",x=>{s+=x;if(s.length>10000000)process.exit(2)});
process.stdin.on("end",()=>{const g=new G("analista-marketing-cain",{armazenamento:null,tarefa:"cobertura-descritiva"});
const events=JSON.parse(s);
for(const e of events){
 if(!/^[0-9a-f]{64}$/.test(e.id)||e.path.length!==3||e.path[0]!=="complete_counts"||!["context_week","context_window"].includes(e.path[1])||!["pooled_observed_rate","equal_group_mean"].includes(e.path[2]))throw Error("invalid");
 g.registrar("strict-gap",e.path[0],"valid-counts",true,1,null,e.id+"-0");
 g.registrar("valid-counts",e.path[1],"aggregate-context",true,1,null,e.id+"-1");
 g.registrar("aggregate-context",e.path[2],"verified-descriptive",true,1,null,e.id+"-2");
}console.log(JSON.stringify(g.exportarJson()));});
