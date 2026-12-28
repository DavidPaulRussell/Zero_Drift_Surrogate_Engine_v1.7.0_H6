"use strict";
// The learner receives text + binary answer strings, the memory graph, and eight probe scenes.
// Numeric axes (3,4,5,2) are provided. There is no dictionary mapping words to roles.
const Reader=(()=>{
 const C=typeof module!=="undefined"&&module.exports?require("./compile"):Circuit;
 const range=n=>Array.from({length:n},(_,i)=>i);
 const mul=(x,y)=>((x+y)**2-(x-y)**2)/4;
 function tokens(text){
   if(typeof text!=="string"||!text.trim()||text.length>240||!/^[A-Za-z ,.?]+$/.test(text))throw Error("Use a short English question with letters, spaces, commas and a final question mark.");
   const t=text.toLowerCase().match(/[a-z]+/g)||[];
   if(!t.length||t.length>36||/[?.]/.test(text.trim().slice(0,-1)))throw Error("Ask one question at a time.");
   return [...new Set(t)].sort();
 }
 function record(g,h){
   if(typeof h!=="string"||h.length>4096||/[^LE.]/.test(h))throw Error("Use only L, E and dots for a history.");
   let code=g.initial;
   for(const event of h)code=C.evaluate(g,code,event).next;
   return code;
 }
 function scene(g,histories){
   if(histories.length!==12)throw Error("Expected twelve records.");
   return histories.map(h=>record(g,h));
 }
 function values(g,codes){
   if(codes.length!==12)throw Error("Expected twelve codes.");
   return codes.map(q=>{const a=C.evaluate(g,q,".").answer;return range(5).map(j=>(a>>j)&1);});
 }
 function catalog(g,worlds){
   if(worlds.length!==8)throw Error("Expected eight scenes.");
   const examples=worlds.map(h=>values(g,scene(g,h)));
   const map={};
   for(let i=0;i<3;i++)for(let b=0;b<4;b++)for(let p=0;p<5;p++)for(let n=0;n<2;n++){
     const bits=examples.map(a=>a[i*4+b][p]^n).join("");
     if(Object.hasOwn(map,bits)||bits.split("1").length%2===0)throw Error("Bad calibration design.");
     map[bits]=[i,b,p,n];
   }
   return map;
 }
 function decode(map,bits){
   if(typeof bits!=="string"||!/^[01]{8}$/.test(bits))throw Error("Eight binary answers are required.");
   if(!Object.hasOwn(map,bits))throw Error("No exact match. Check the eight answers.");
   return map[bits].slice();
 }
 function fit(map,examples,degree=2){
   if(![1,2].includes(degree)||!examples.length)throw Error("Invalid training inputs.");
   const rows=examples.map(({text,bits})=>({x:tokens(text),y:decode(map,bits)}));
   const vocab=[...new Set(rows.flatMap(r=>r.x))].sort(),support=new Map();
   for(let j=0;j<rows.length;j++){
     const words=rows[j].x;
     for(let k=0;k<words.length;k++){
       const add=t=>{if(!support.has(t))support.set(t,[]);support.get(t).push(j);};
       add(words[k]);
       if(degree===2)for(const b of words.slice(k+1))add(words[k]+" "+b);
     }
   }
   // Pure terms fire only on examples with the requested axis value.
   // Greedy cover. Prefer larger new coverage, then shorter terms, then lexical order.
   function head(axis,value){
     const remain=new Set(range(rows.length).filter(j=>rows[j].y[axis]===value));
     if(!remain.size)throw Error("An output value was never observed.");
     const all=[...support].filter(([t,ids])=>ids.every(j=>remain.has(j))).sort(([a],[b])=>a.split(" ").length-b.split(" ").length||(a<b?-1:a>b?1:0));
     const terms=[];
     while(remain.size){
       let chosen=null,top=0;
       for(const entry of all){
         const k=entry[1].filter(j=>remain.has(j)).length;
         if(k>top){top=k;chosen=entry;}
       }
       if(!chosen)break;
       terms.push(chosen[0].split(" "));for(const j of chosen[1])remain.delete(j);
     }
     return {terms,uncovered:remain.size};
   }
   const heads=[3,4,5].map((m,k)=>range(m).map(j=>head(k,j)));
   heads.push([head(3,1)]);
   return {degree,vocab,heads};
 }
 function select(model,text){
   const x=tokens(text),unknown=x.filter(w=>!model.vocab.includes(w));
   if(unknown.length)return {ok:false,reason:"Unfamiliar words · "+unknown.join(", "),unknown};
   const active=model.heads.map(group=>group.map(h=>h.terms.filter(t=>t.reduce((z,w)=>mul(z,+x.includes(w)),1)===1)));
   const route=[];
   for(let k=0;k<3;k++){
     const fires=range(active[k].length).filter(i=>active[k][i].length);
     if(fires.length!==1)return {ok:false,reason:(fires.length?"Conflicting":"Missing")+" "+["item","notebook","time relation"][k]+" evidence.",active};
     route.push(fires[0]);
   }
   route.push(+(active[3][0].length>0));
   return {ok:true,route,active};
 }
 // Execute the factored selection. All memory entries are consumed by the arithmetic readout.
 function read(a,[i,b,p,n]){
   const address=range(12).map(j=>mul(+(i===Math.floor(j/4)),+(b===j%4)));
   const row=range(5).map(j=>a.reduce((s,f,k)=>s+mul(address[k],f[j]),0));
   const v=row.reduce((s,x,j)=>s+mul(+(p===j),x),0);
   return {row,raw:v,answer:v+n-2*mul(v,n)};
 }
 function ask(model,g,codes,text){
   const r=select(model,text);
   return r.ok?{...r,...read(values(g,codes),r.route)}:r;
 }
 return {tokens,mul,record,scene,values,catalog,decode,fit,select,read,ask};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=Reader;
