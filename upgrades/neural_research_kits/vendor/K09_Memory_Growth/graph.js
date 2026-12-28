"use strict";
const Graph=(()=>{
 const D=typeof module!=="undefined"&&module.exports?require("./discover"):Discover;
 function compile(fit,reduce=true){
   const names=fit.names.slice(),nodes=[],cache=new Map(),gates={};
   const put=node=>{const s=JSON.stringify(node);if(!cache.has(s)){cache.set(s,nodes.length);nodes.push(node);}return cache.get(s);};
   const ids=Object.fromEntries(names.map(w=>[w,put(["input",w])]));
   const lin=(edges,bias=0)=>{
     if(!bias&&edges.length===1&&edges[0][1]===1)return edges[0][0];
     return put(["linear",bias,...edges]);
   };
   function times(u,v){
     if(u>v)[u,v]=[v,u];
     const p=put(["square",lin([[u,1],[v,1]])]),q=put(["square",lin([[u,1],[v,-1]])]);
     return lin([[p,0.25],[q,-0.25]]);
   }
   const polynomial=terms=>{
     let bias=0;const edges=[];
     for(const {c,vars} of terms){
       if(!vars.length)bias+=c;else edges.push([vars.map(v=>ids[v]).reduce(times),c]);
     }
     return lin(edges,bias);
   };
   const rules=fit.rows.map(r=>reduce?D.factor(r):{kind:"full",target:r.target,terms:r.terms});
   const out=rules.map(r=>{
     const x=ids[r.target];
     if(r.kind==="keep")return x;
     if(r.kind==="full")return polynomial(r.terms);
     const g=polynomial(r.terms);gates[r.target]=g;
     const delta=lin([[ids[r.source],1],[x,-1]]);
     return lin([[x,1],[times(g,delta),1]]);
   });
   return {names,nodes,out,gates,rules};
 }
 function bind(net,order=net.names){
   if(order.length!==net.names.length||new Set(order).size!==order.length||net.names.some(k=>!order.includes(k)))throw Error("Missing, duplicate or unknown field.");
   const input=net.nodes.map(q=>q[0]==="input"?order.indexOf(q[1]):-1),dest=net.names.map(k=>order.indexOf(k));
   return function next(mask,trace=false){
     if(!Number.isInteger(mask)||mask<0||mask>=(1<<order.length))throw Error("Invalid board.");
     const z=[];
     for(let j=0;j<net.nodes.length;j++){
       const t=net.nodes[j];
       if(t[0]==="input")z.push((mask>>input[j])&1);
       else if(t[0]==="square")z.push(z[t[1]]**2);
       else if(t[0]==="linear"){
         let v=t[1];for(let k=2;k<t.length;k++)v+=z[t[k][0]]*t[k][1];z.push(v);
       }else throw Error("Unknown graph instruction.");
     }
     let result=0;
     net.out.forEach((id,i)=>{
       if(z[id]!==0&&z[id]!==1)throw Error("Nonbinary write.");
       result|=z[id]<<dest[i];
     });
     return trace?{result,gates:Object.fromEntries(Object.entries(net.gates).map(([w,id])=>[w,z[id]]))}:result;
   };
 }
 function size(net){return {nodes:net.nodes.length,squares:net.nodes.filter(a=>a[0]==="square").length};}
 function format(terms,fn=s=>s){
   return terms.map(({c,vars},k)=>(c<0?(k?" − ":"−"):(k?" + ":""))+(Math.abs(c)===1&&vars.length?"":Math.abs(c))+vars.map(fn).join("·")).join("")||"0";
 }
 return {compile,bind,size,format};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=Graph;
