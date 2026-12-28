"use strict";
// No teaching data or vocabulary of verbs. The external inventory identifies
// people and object addresses. Every lexical decision and local map is in the export.
const Engine=(()=>{
 const check=(ok,s)=>{if(!ok)throw Error(s);};
 function encode(schema,s){
   check(typeof s==="string"&&s.length<=300,"Require a single short sentence.");
   const m=/^([a-zA-Z]+(?:\s+[a-zA-Z]+)*)[.?]?$/.exec(s.trim());
   check(m,"Use words and one optional final period or question mark.");
   const raw=m[1].toLowerCase().split(/\s+/),words=[],names=[];
   const people=schema.people.map(z=>z.toLowerCase());
   let item=-1;
   for(let j=0;j<raw.length;j++){
     const p=people.indexOf(raw[j]);
     const i=schema.items.indexOf(raw[j]+" "+raw[j+1]);
     if(p>=0){
       check(!names.includes(p+1)&&names.length<2,"Need at most two distinct participants.");
       names.push(p+1);words.push("@"+names.length);
     }else if(i>=0){
       check(item<0,"Use exactly one known object.");item=i;words.push("#");j++;
     }else words.push(raw[j]);
   }
   check(item>=0,"Missing or unknown object.");
   return {words,names,item};
 }
 // Compile the portable graph into numeric evaluators without eval or dynamic code.
 function bindGraph(g){
   const ok=(i,n)=>Number.isInteger(i)&&i>=0&&i<n;
   const ops=g.nodes.map(([tag,...args],i)=>{
     if(tag==="input"&&ok(args[0],g.width))return [0,args[0]];
     if(tag==="square"&&ok(args[0],i))return [1,args[0]];
     if(tag==="linear"&&Number.isFinite(args[0])&&args.slice(1).every(([a,c])=>ok(a,i)&&Number.isFinite(c)))
       return [2,args[0],args.slice(1)];
     throw Error("Invalid graph node "+i);
   });
   check(g.out.every(i=>ok(i,ops.length)),"Invalid output node");
   return v=>{
     check(v.length===g.width,"Invalid input width");
     const z=new Float64Array(ops.length);
     for(let i=0;i<ops.length;i++){
       const [op,a,d]=ops[i];
       let t=op===0?v[a]:op===1?z[a]*z[a]:a;
       if(op===2)for(const [k,c] of d)t+=z[k]*c;
       z[i]=t;
     }
     return g.out.map(i=>{check(z[i]===0||z[i]===1,"Nonbinary network output");return z[i];});
   };
 }
 function bind(model){
   check(model.format==="ownership-14","Wrong model format");
   const s=model.schema,people=[null,...s.people];
   const lex=new Map(model.lexicon),readers=model.readers.map(r=>({...r,run:bindGraph(r.graph)}));
   const writers=model.actions.map(a=>bindGraph(a.graph));
   function analyze(text){
     const parsed=encode(s,text),{words,names}=parsed;
     const keys=words.map(w=>{check(lex.has(w),"Unknown word or slot: "+w);return lex.get(w);});
     const reader=readers.find(r=>r.length===keys.length);
     check(reader,"No learned path of this length.");
     const v=reader.tests.map(([p,allowed])=>Number(allowed.includes(keys[p])));
     const votes=reader.run(v);
     check(votes.reduce((a,b)=>a+b,0)===1,votes.includes(1)?"Ambiguous effect.":"Unsupported wording.");
     const id=votes.indexOf(1),action=model.actions[id];
     check(names.length===action.n,"Participant count mismatch.");
     if(model.checkPunctuation&&text.trim().endsWith("?"))check(action.reply,"A question mark cannot assert ownership.");
     return {...parsed,keys,id};
   }
   function effect(parsed,before){
     const {names,id}=parsed;
     check(Number.isInteger(before)&&before>=0&&before<people.length,"Invalid prior owner.");
     const domain=[0,...names],other=domain.length;
     const col=domain.includes(before)?domain.indexOf(before):other;
     const one=Array.from({length:other+1},(_,i)=>Number(i===col));
     const out=writers[id](one),write=out.slice(0,other+1),read=out.slice(other+1);
     function expand(row,optional=false){
       const n=row.reduce((a,b)=>a+b,0);
       if(!n&&optional)return undefined;
       check(n===1,"Invalid local distribution.");
       const k=row.indexOf(1);
       if(k===other){check(col===other,"Cannot create anonymous owner");return before;}
       return domain[k];
     }
     return {after:expand(write),answer:expand(read,true)};
   }
   function operator(parsed){
     return people.map((_,i)=>effect(parsed,i).after);
   }
   // Immutable transition. A rejected line cannot edit the supplied state.
   function step(memory,text){
     check(Array.isArray(memory)&&memory.length===s.items.length&&memory.every(i=>Number.isInteger(i)&&i>=0&&i<people.length),"Invalid memory");
     const p=analyze(text),before=memory[p.item],v=effect(p,before),next=memory.slice();
     next[p.item]=v.after;
     return {...p,text,before,...v,memory:next};
   }
   return {analyze,effect,operator,step,reset:()=>s.items.map(()=>0),owner:i=>i===0?"Unassigned":people[i]};
 }
 return {bind,encode};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=Engine;
