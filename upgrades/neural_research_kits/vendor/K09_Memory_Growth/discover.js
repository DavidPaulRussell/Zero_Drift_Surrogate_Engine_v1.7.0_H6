"use strict";
// Names are labels for the input and output wires. No verb, rule or action library
// is visible to the fitter. The callback must reset the experiment on every query.
const Discover=(()=>{
 const range=n=>Array.from({length:n},(_,i)=>i),bit=(n,i)=>(n>>i)&1;
 const check=(v,msg)=>{if(!v)throw Error(msg);};
 function subsets(n,k){
   const groups=[];
   function visit(s,a){
     if(a.length===k){groups.push(a);return;}
     for(let j=s;j<n;j++)visit(j+1,[...a,j]);
   }
   visit(0,[]);return groups;
 }
 function project(mask,ids){return ids.reduce((a,i,k)=>a+(bit(mask,i)<<k),0);}
 function coverage(n,k,pool){
   return subsets(n,k).reduce((count,g)=>count+new Set(pool.map(x=>project(x,g))).size,0);
 }
 // Label-free greedy design. Every k positions see every local input string.
 function design(n=12,k=4){
   check(n>0&&n<=12&&k>0&&k<=5&&k<=n,"Invalid design size");
   const groups=subsets(n,k),size=1<<n,m=groups.length;
   const table=new Uint32Array(size*m),seen=new Uint32Array(m);
   for(let b=0;b<size;b++)for(let j=0;j<m;j++)table[b*m+j]=1<<project(b,groups[j]);
   const out=[];
   for(let left=m*(1<<k);left;){
     let best=-1,top=0;
     for(let b=0;b<size;b++){
       let s=0;const off=b*m;
       for(let j=0;j<m;j++)s+=!(table[off+j]&seen[j]);
       if(s>top){top=s;best=b;}
     }
     check(top>0,"Coverage stalled");
     for(let j=0;j<m;j++)seen[j]|=table[best*m+j];
     out.push(best);left-=top;
   }
   return out;
 }
 function diff(table){
   const t=table.slice();
   for(let p=1;p<t.length;p*=2)for(let i=0;i<t.length;i++)if(i&p)t[i]-=t[i-p];
   return t;
 }
 function terms(ids,values){
   return diff(values).flatMap((c,m)=>c?[{c,vars:ids.filter((v,i)=>bit(m,i))}]:[]);
 }
 function fit(names,seed,observe,cap=4){
   const n=names.length,N=1<<n;
   check(n>=cap&&n<=12&&new Set(names).size===n&&names.every(w=>typeof w==="string"&&w.length),"Invalid schema");
   const valid=x=>Number.isInteger(x)&&x>=0&&x<N;
   check(seed.every(valid)&&coverage(n,cap,seed)===subsets(n,cap).length*(1<<cap),"Missing local input patterns.");
   const data=new Map(),edges=[];
   const ask=x=>{
     if(!data.has(x)){
       const y=observe(x);
       check(valid(y),"Invalid response");data.set(x,y);
     }
     return data.get(x);
   };
   seed.forEach(ask);
   const supports=range(n).map(()=>[]);
   function examine(i){
     const ids=supports[i],table=Array(1<<ids.length).fill(null),reps=[];
     for(const [x,out] of data){
       const k=project(x,ids),y=bit(out,i);
       if(table[k]!==null&&table[k]!==y)return {clash:[reps[k],x]};
       if(table[k]===null)reps[k]=x;
       table[k]=y;
     }
     check(table.every(x=>x!==null),"Incomplete local table.");
     return {target:names[i],inputs:ids.map(k=>names[k]),table,terms:terms(ids.map(k=>names[k]),table)};
   }
   // New probes for later outputs can reveal earlier contradictions. Recheck all.
   for(;;){
     let grew=false;
     for(let i=0;i<n;i++){
       const conflict=examine(i).clash;if(!conflict)continue;
       check(supports[i].length<cap,"More inputs needed for "+names[i]+", or conflicting data.");
       let [a,b]=conflict;const start=data.size;
       const path=[[a,b]];
       while(((a^b)&((a^b)-1))!==0){
         const which=range(n).filter(j=>bit(a^b,j));
         const mid=which.slice(0,Math.floor(which.length/2)).reduce((z,j)=>z^(1<<j),a);
         if(bit(ask(mid),i)===bit(ask(a),i))a=mid;else b=mid;
         path.push([a,b]);
       }
       const j=Math.log2(a^b);
       check(Number.isInteger(j)&&!supports[i].includes(j)&&bit(ask(a),i)!==bit(ask(b),i),"Invalid witness");
       supports[i].push(j);supports[i].sort((a,b)=>a-b);
       edges.push({from:names[j],to:names[i],a,b,ya:bit(ask(a),i),yb:bit(ask(b),i),extra:data.size-start,path});
       grew=true;
     }
     if(!grew)break;
   }
   return {names,cap,pool:seed.length,examples:[...data],edges,rows:range(n).map(examine)};
 }
 // Optional lossless rewrite, after the entire polynomial is known.
 // A proposed gate may use neither the source nor the old destination bit.
 function factor(row){
   const {inputs,table,target}=row;
   if(inputs.length===1&&inputs[0]===target&&table.join("")==="01")return {kind:"keep",target};
   for(const source of inputs)if(source!==target){
     const ids=inputs.filter(x=>x!==source&&x!==target),g=[];
     const F=(x,y,m)=>table[inputs.reduce((z,w,i)=>z+((w===target?x:w===source?y:bit(m,ids.indexOf(w)))<<i),0)];
     let ok=true;
     for(let m=0;m<1<<ids.length;m++){
       const gate=F(0,1,m);g.push(gate);
       for(let x=0;x<2;x++)for(let y=0;y<2;y++)if(F(x,y,m)!==(gate?y:x))ok=false;
     }
     if(ok)return {kind:"copy",target,source,controls:ids,table:g,terms:terms(ids,g)};
   }
   return {kind:"full",target,terms:row.terms};
 }
 return {fit,factor,terms,design,coverage,subsets,bit,project};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=Discover;
