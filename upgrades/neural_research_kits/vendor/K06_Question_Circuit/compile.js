"use strict";
// Assign binary codes to learned states. The current listing is always bit 0.
// Binary finite differences give multilinear polynomials. Repeated factors share graph nodes.
const Circuit=(()=>{
 const range=n=>Array.from({length:n},(_,j)=>j);
 const bit=(x,j)=>(x>>j)&1;
 const seq=n=>range(n).map(j=>j?"m"+j:"r");
 function differences(vals){
   const a=vals.slice();
   for(let b=1;b<a.length;b*=2)for(let j=0;j<a.length;j++)if(j&b)a[j]-=a[j-b];
   return a;
 }
 function make(m,mask,d,codes){
   const n=1<<d,vars=seq(d).concat(["l","e"]),valid=Array(n).fill(-1);
   codes.forEach((v,i)=>{
     if(valid[v]!==-1||bit(v,0)!==bit(m.out[i],0))throw Error("Invalid state encoding");
     valid[v]=i;
   });
   // Invalid codes are irrelevant to the proved domain. Use a partner to complete the cube.
   const idx=valid.map((i,q)=>i>=0?i:valid[q^1]>=0?valid[q^1]:0);
   const polys={};
   for(let j=0;j<d;j++){
     const tables=range(3).map(k=>idx.map((i,q)=>{
       if(j===0&&valid[q]<0)return k===2?bit(q,0):+(k===0);
       return bit(codes[m.next[i][k]],j);
     }));
     const [l,e,rest]=tables;
     const terms=[];
     for(const [event,values] of [[0,rest],[n,l.map((v,i)=>v-rest[i])],[n*2,e.map((v,i)=>v-rest[i])]]){
       differences(values).forEach((c,s)=>{if(c)terms.push([c,event+s]);});
     }
     polys["next"+j]=terms;
   }
   const selected=range(5).filter(j=>j===0||bit(mask,j-1));
   for(const j of selected){
     const y=idx.map((i,q)=>j===0?bit(q,0):bit(m.out[i],j));
     polys["answer"+j]=differences(y).flatMap((c,b)=>c?[[c,b]]:[]);
   }
   const nodes=[],put=node=>nodes.push(node)-1;
   const inputs=vars.map(name=>put({op:"input",name}));
   const cache=new Map(),lookup=new Map();
   const linear=(edges,bias=0)=>{
     const nonzero=edges.filter(([i,w])=>w);
     if(!bias&&nonzero.length===1&&nonzero[0][1]===1)return nonzero[0][0];
     const key=bias+"|"+nonzero.map(([i,w])=>i+":"+w).join("/");
     if(!lookup.has(key))lookup.set(key,put({op:"linear",edges:nonzero,bias}));
     return lookup.get(key);
   };
   const square=id=>put({op:"square",id});
   function product(b){
     if(cache.has(b))return cache.get(b);
     let j=31-Math.clz32(b),rs=b^(1<<j),x=inputs[j];
     if(!rs)return x;
     let z=product(rs);
     const a=square(linear([[z,1],[x,1]])),c=square(linear([[z,1],[x,-1]]));
     const out=linear([[a,.25],[c,-.25]]);
     cache.set(b,out);return out;
   }
   const emit=terms=>linear(terms.filter(t=>t[1]).map(([c,b])=>[product(b),c]),terms.find(t=>!t[1])?.[0]||0);
   const next=range(d).map(i=>emit(polys["next"+i])),read=selected.map(j=>emit(polys["answer"+j]));
   return {mask,d,vars,initial:codes[0],codes:codes.slice(),selected,polys,nodes,next,read};
 }
 const size=g=>g.nodes.length*10000+Object.values(g.polys).reduce((s,t)=>s+t.length,0);
 function build(m,mask,extra,refine=true){
   const rank=[0,0],d=extra+1,code=m.out.map(out=>(rank[out&1]++<<1)+(out&1));
   if(Math.max(...code)>=(1<<d))throw Error("Insufficient hidden bits.");
   let best=make(m,mask,d,code),start=best.nodes.length,passes=0;
   // Strictly descending pair swaps within the same visible group. Keep the initial code zero.
   while(refine&&passes<20){
     let winner=best;
     for(let a=1;a<(1<<d);a++)for(let b=a+2;b<(1<<d);b+=2){
       if(!best.codes.includes(a)&&!best.codes.includes(b))continue;
       const changed=best.codes.map(x=>x===a?b:x===b?a:x);
       const trial=make(m,mask,d,changed);if(size(trial)<size(winner))winner=trial;
     }
     if(winner===best)break;best=winner;passes++;
   }
   return {...best,baselineNodes:start,passes};
 }
 function evaluate(g,q,event){
   if(!g.codes.includes(q))throw Error("Not a reachable state code.");
   if(!["L","E","."].includes(event))throw Error("Unknown event");
   const inputs=range(g.d).map(i=>bit(q,i)).concat([+(event==="L"),+(event==="E")]),z=[];
   let k=0;
   for(let a of g.nodes){
     switch(a.op){
       case "input":z.push(inputs[k++]);break;
       case "linear":z.push(a.edges.reduce((v,[j,c])=>v+c*z[j],a.bias));break;
       case "square":z.push(z[a.id]**2);break;
       default:throw Error("Unknown instruction");
     }
   }
   function pack(ids,bits){
     return ids.reduce((v,id,i)=>{
       if(z[id]!==0&&z[id]!==1)throw Error("Nonbinary activation at output");
       return v+(z[id]<<bits[i]);
     },0);
   }
   const next=pack(g.next,range(g.d)),answer=pack(g.read,g.selected);
   if(!g.codes.includes(next))throw Error("Unreachable next code.");
   return {answer,next};
 }
 function trace(g,word){
   let q=g.initial;const rows=[];
   for(let j=0;j<=word.length;j++){
     const {answer,next}=evaluate(g,q,word[j]||".");
     rows.push({step:j,event:word[j-1]||"",code:q,answer});q=next;
   }
   return rows;
 }
 function format(g,terms){
   return terms.map(([c,b],i)=>{
     const f=g.vars.filter((_,k)=>bit(b,k));
     return (c<0?(i?" − ":"−"):i?" + ":"")+(Math.abs(c)===1&&f.length?"":Math.abs(c))+f.join("·");
   }).join("")||"0";
 }
 // Read-only head. A question without an output is unavailable.
 function ask(g,code,j){
   if(!g.selected.includes(j))return null;
   const y=evaluate(g,code,".").answer;
   let s=0;
   for(const i of g.selected){
     const a=bit(y,i),q=Number(j===i);
     s+=((q+a)**2-(q-a)**2)/4;
   }
   return s;
 }
 return {build,evaluate,trace,ask,format};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=Circuit;
