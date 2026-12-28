"use strict";
// A finite candidate search that sees answers to words only. No task names, counters,
// hidden state, or memory size are supplied to this module. See the paper for lineage.
const Learn=(()=>{
 const symbols=["L","E","."];
 const ensure=(ok,s)=>{if(!ok)throw Error(s);};
 function* words(n){
   let last=[""];yield "";
   for(let k=0;k<n;k++){last=last.flatMap(s=>symbols.map(c=>s+c));yield*last;}
 }
 function run(machine,h,i=0){
   for(const a of h){
     const j=symbols.indexOf(a);ensure(j!==-1,"Bad event");
     i=machine.next[i][j];
   }
   return i;
 }
 // Use output signatures over a suffix set. Rows remain distinct when we add suffixes.
 function fit(ask,maxLength=6){
   const memo=new Map(),suffixes=[""],rows=[""],rounds=[];
   const query=h=>{
     if(!memo.has(h)){
       let y=ask(h);
       ensure(Number.isInteger(y)&&y>=0,"Expected an integer answer vector.");
       memo.set(h,y);
     }
     return memo.get(h);
   };
   let unique=0,maxQuery=0;
   for(let round=0;round<40;round++){
     const signature=h=>suffixes.map(s=>query(h+s)).join(",");
     const index=new Map(rows.map((s,i)=>[signature(s),i]));
     ensure(index.size===rows.length,"Merged representatives.");
     const next=[];
     for(let i=0;i<rows.length;i++){
       next[i]=symbols.map(a=>{
         const h=rows[i]+a,k=signature(h);
         if(!index.has(k)){
           ensure(rows.length<64,"Search exceeds the research bound.");
           index.set(k,rows.length);rows.push(h);
         }
         return index.get(k);
       });
     }
     const out=rows.map(query),machine={alphabet:symbols,rows:rows.slice(),out,next};
     let miss=null;
     for(const h of words(maxLength)){
       const got=out[run(machine,h)],expected=query(h);
       if(got!==expected){miss={h,got,expected};break;}
     }
     unique=memo.size;for(const w of memo.keys())maxQuery=Math.max(maxQuery,w.length);
     rounds.push({size:rows.length,miss,queries:unique,suffixes:suffixes.slice()});
     if(!miss)return {...machine,rounds,unique,maxQuery,challengeBound:maxLength};
     const before=suffixes.length;
     for(let j=1;j<=miss.h.length;j++){
       const s=miss.h.slice(-j);if(!suffixes.includes(s))suffixes.push(s);
     }
     ensure(suffixes.length>before,"No progress from example.");
   }
   throw Error("Refinement budget exhausted.");
 }
 // A shortest common continuation yielding different answers for a pair of states.
 function distinguish(machine,a,b){
   const queue=[[a,b,""]],seen=new Set();
   for(let [i,j,s] of queue){
     if(i===j)continue;
     const key=i+","+j;if(seen.has(key))continue;seen.add(key);
     if(machine.out[i]!==machine.out[j])return s;
     // Prefer an idle step on equal-length ties, so the time window is easy to see.
     for(let k of [2,0,1])queue.push([machine.next[i][k],machine.next[j][k],s+symbols[k]]);
   }
   return null;
 }
 function certificate(m){
   const witnesses=[],groups=[0,0];
   m.rows.forEach((a,i)=>{
     ensure(run(m,a)===i,"Unreachable state");
     groups[m.out[i]&1]++;
     for(let j=0;j<i;j++){
       const s=distinguish(m,j,i);
       ensure(s!==null,"Indistinguishable pair.");
       witnesses.push({a:j,b:i,tail:s});
     }
   });
   return {groups,extra:Math.ceil(Math.log2(Math.max(...groups))),witnesses};
 }
 return {words,symbols,fit,run,distinguish,certificate};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=Learn;
