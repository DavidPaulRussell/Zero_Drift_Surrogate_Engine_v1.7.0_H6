"use strict";
// Compiles learned evidence and the read operation into one feed-forward arithmetic DAG.
// Inputs are binary word indicators followed by the 60 outputs from Experiment 07.
const Network=(()=>{
 const range=n=>Array.from({length:n},(_,i)=>i);
 function compile(m){
   const nodes=[],put=r=>nodes.push(r)-1;
   const input=()=>put(["in"]),sum=(a,b=0)=>put(["linear",b,...a.map(x=>Array.isArray(x)?x:[x,1])]);
   const square=x=>put(["square",x]),step=x=>put(["step",x]);
   const product=(x,y)=>sum([[square(sum([x,y])),.25],[square(sum([x,[y,-1]])),-.25]]);
   const words=m.vocab.map(input),memory=range(60).map(input);
   const gates=m.heads.map(group=>group.map(h=>{
     const terms=h.terms.map(t=>t.map(w=>words[m.vocab.indexOf(w)]).reduce(product));
     return step(sum(terms,-.5));
   }));
   const unique=gates.slice(0,3).map(gg=>sum([step(sum(gg,-.5)),[step(sum(gg,-1.5)),-1]]));
   const valid=step(sum(unique,-2.5));
   const addresses=gates[0].flatMap(i=>gates[1].map(b=>product(i,b)));
   const row=range(5).map(j=>sum(addresses.map((z,k)=>product(z,memory[5*k+j]))));
   const raw=sum(row.map((v,i)=>product(v,gates[2][i]))),n=gates[3][0];
   const answer=sum([raw,n,[product(raw,n),-2]]);
   return {vocab:m.vocab,nodes,gates,row,raw,answer,valid};
 }
 function run(net,tokens,values){
   const unknown=tokens.filter(w=>!net.vocab.includes(w));
   if(unknown.length)return {ok:false,reason:"Unfamiliar words · "+unknown.join(", ")};
   const x=net.vocab.map(w=>+tokens.includes(w)).concat(values.flat());
   if(x.length!==net.vocab.length+60||x.some(v=>v!==0&&v!==1))throw Error("Expected binary inputs.");
   let i=0;const z=[];
   for(const a of net.nodes){
     switch(a[0]){
       case "in":z.push(x[i++]);break;
       case "linear":{let t=a[1];for(let j=2;j<a.length;j++)t+=z[a[j][0]]*a[j][1];z.push(t);break;}
       case "square":z.push(z[a[1]]**2);break;
       case "step":z.push(+(z[a[1]]>=0));break;
       default:throw Error("Unknown node.");
     }
   }
   if(!z[net.valid])return {ok:false,reason:"Missing or conflicting evidence."};
   const route=net.gates.slice(0,3).map(g=>g.findIndex(j=>z[j]===1)).concat(z[net.gates[3][0]]);
   return {ok:true,route,row:net.row.map(j=>z[j]),raw:z[net.raw],answer:z[net.answer]};
 }
 return {compile,run};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=Network;
