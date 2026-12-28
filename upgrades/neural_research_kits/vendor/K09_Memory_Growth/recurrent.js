"use strict";
// No access to the teacher. All memory and patch terms come from the observed tables.
const Recurrent=(()=>{
 const node=typeof module!=="undefined"&&module.exports;
 const G=node?require("./graph"):Graph;
 const range=n=>Array.from({length:n},(_,i)=>i);
 function compile(m,base,reuse){
   if(reuse===undefined){
     const a=compile(m,base,false),b=compile(m,base,true);
     return b.nodes.length<a.nodes.length?b:a;
   }
   const old=G.compile({names:m.names,rows:m.tables[0].visible});
   if(JSON.stringify(old)!==JSON.stringify(base))throw Error("Initial visible graph differs from the supplied base.");
   const states=m.tables.length,names=m.names.concat(range(m.bits).map(i=>"h"+i));
   const nodes=base.nodes.slice(),cache=new Map(nodes.map((n,i)=>[JSON.stringify(n),i]));
   const put=t=>{const s=JSON.stringify(t);if(!cache.has(s)){cache.set(s,nodes.length);nodes.push(t);}return cache.get(s);};
   const ids=Object.fromEntries(names.map(w=>[w,put(["input",w])]));
   const lin=(a,b=0)=>!b&&a.length===1&&a[0][1]===1?a[0][0]:put(["linear",b,...a]);
   const mul=(x,y)=>{
     if(x>y)[x,y]=[y,x];
     const u=put(["square",lin([[x,1],[y,1]])]),v=put(["square",lin([[x,1],[y,-1]])]);
     return lin([[u,.25],[v,-.25]]);
   };
   // For state masks 0..K-1 every submask also exists. Finite differences on
   // the submasks give a multilinear extension on this valid code set.
   function difference(rows,q){
     const terms=new Map();
     for(let p=0;p<=q;p++)if((p&q)===p){
       const parity=(q^p).toString(2).split("1").length-1;
       for(const {c,vars} of rows[p].terms){
         const key=JSON.stringify(vars);terms.set(key,(terms.get(key)||0)+(parity%2?-c:c));
       }
     }
     return Array.from(terms,([k,c])=>({c,vars:JSON.parse(k)})).filter(t=>t.c!==0);
   }
   // Optional exact reuse pass. Equate polynomials on binary inputs by reducing
   // repeated powers to one. No extra observations, state labels or board-specific rules.
   const key=terms=>{
     const dict=new Map();
     for(const {c,vars} of terms){
       const k=JSON.stringify([...new Set(vars)].sort());dict.set(k,(dict.get(k)||0)+c);
     }
     return JSON.stringify([...dict].filter(p=>p[1]).sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0));
   };
   const neg=t=>t.map(e=>({...e,c:-e.c}));
   const square=t=>t.flatMap(a=>t.map(b=>({c:a.c*b.c,vars:a.vars.concat(b.vars)})));
   const wires=m.names.map(w=>({label:w,id:ids[w],terms:[{c:1,vars:[w]}]}));
   m.tables[0].visible.forEach((r,i)=>{
     if(!wires.some(a=>a.id===base.out[i]))wires.push({label:"base("+r.target+")",id:base.out[i],terms:r.terms});
   });
   const book=new Map(),used=[];
   const register=(t,expr,emit)=>{const k=key(t);if(!book.has(k))book.set(k,{expr,emit});};
   if(reuse){
     for(const a of wires)register(a.terms,a.label,()=>a.id);
     for(const a of wires)for(const b of wires)if(a.id!==b.id){
       const d=a.terms.concat(neg(b.terms)),label=a.label+" - "+b.label;
       const emit=()=>lin([[a.id,1],[b.id,-1]]);
       register(d,label,emit);
       if(a.id<b.id){
         const sq=square(d),emitSq=()=>put(["square",emit()]);
         register(sq,"("+label+")^2",emitSq);
         register([{c:1,vars:[]}].concat(neg(sq)),"1 - ("+label+")^2",()=>lin([[emitSq(),-1]],1));
       }
     }
   }
   const poly=terms=>{
     const edges=[];let bias=0;
     for(const {c,vars} of terms){
       if(!vars.length)bias+=c;else edges.push([vars.map(w=>ids[w]).reduce(mul),c]);
     }
     return lin(edges,bias);
   };
   const equations=[],out=names.map((w,i)=>{
     const visible=i<m.names.length;
     const slices=m.tables.map(r=>visible?r.visible[i]:r.memory[i-m.names.length]);
     const edges=[],parts=[];
     if(visible)edges.push([base.out[i],1]);
     for(let q=visible?1:0;q<states;q++){
       const terms=difference(slices,q);if(!terms.length)continue;
       const vars=range(m.bits).filter(t=>(q>>t)&1).map(t=>"h"+t);
       parts.push({vars,terms});
       const pick=book.get(key(terms));
       const v=pick?pick.emit():poly(terms);
       if(pick&&terms.length>1)used.push({target:w,mask:q,expr:pick.expr});
       edges.push([vars.length?mul(vars.map(t=>ids[t]).reduce(mul),v):v,1]);
     }
     if(parts.length||!visible)equations.push({target:w,visible,parts});
     return lin(edges);
   });
   return {names,nodes,out,states,bits:m.bits,initial:0,baseCount:base.nodes.length,equations,used};
 }
 function bind(net){
   const run=G.bind(net);
   return function step(q,x){
     if(!Number.isInteger(q)||q<0||q>=net.states)throw Error("Invalid or unused memory code.");
     if(!Number.isInteger(x)||x<0||x>=4096)throw Error("Expected a board in 0..4095.");
     const y=run((q<<12)|x),state=y>>12;
     if(state>=net.states)throw Error("Unreachable memory code emitted.");
     return {board:y&4095,state};
   };
 }
 return {compile,bind};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=Recurrent;
