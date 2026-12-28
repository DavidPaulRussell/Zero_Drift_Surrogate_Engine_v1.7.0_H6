"use strict";
// An optional audit can challenge even a unanimous prediction. No teacher imports.
// The callback exposes one final bit per test, with no access to internal transitions.
const Expand=(()=>{
 const L=typeof module!=="undefined"&&module.exports?require("./learner"):Learner;
 function study(S,answer,options={}){
   const ledger=new Map(),queries=[];
   let phase="split";
   function ask(word){
     if(!ledger.has(word)){
       const y=answer(word);
       if(y!==0&&y!==1)throw Error("Expected a binary observation");
       ledger.set(word,y);queries.push({phase,word,y});
     }
     return ledger.get(word);
   }
   let s;
   if(options.replay){
     let state=L.start(S);
     for(const row of options.replay){
       const j=S.tests.indexOf(row.word);
       if(j<0)throw Error("Invalid test");
       state=L.advance(S,state,j,ask(row.word));
     }
     if(state.ids.length!==1)throw Error("Expected a resolved initial transcript");
     s={...state,reason:"unique within family",model:L.model(S,state.ids[0])};
   }else s=L.session(S,ask,options);
   const out={reason:s.reason,log:s.log,left:s.ids.length,queries,
     candidate:s.model,model:s.model,witness:L.witness(S,s.ids)};
   if(!s.model||options.audit===false)return out;
   // A predeclared, bounded stress test. One terminal K follows 1..4 repeats.
   phase="audit";
   const probes=[];
   for(let n=1;n<=4;n++)for(const a of L.symbols)probes.push(a.repeat(n)+"K");
   let failure=null;
   for(const word of probes){
     const expected=L.run(s.model,word),actual=ask(word);
     if(expected!==actual){failure={word,expected,actual};break;}
   }
   if(!failure){out.reason="passed bounded audit";return out;}
   out.failure=failure;out.model=null;out.reason="inconsistent with initial family";
   // Prefixes reach states. Suffixes ending with K distinguish those states.
   phase="distinguish";
   const heads=Array.from(failure.word,(_,i)=>failure.word.slice(0,i));
   const tails=Array.from(failure.word,(_,i)=>failure.word.slice(-1-i));
   const rows=heads.map(p=>tails.map(t=>ask(p+t)).join(""));
   const count=new Set(rows).size;
   out.certificate={heads,tails,rows,lowerBound:count};
   if(count>4){out.reason="requires more than four states";return out;}
   if(count!==4||heads.length!==4)return out;
   // Four distinct rows exhaust the enlarged four-state bound. If every
   // one-step extension has a matching row, its transition is forced.
   phase="complete";
   const next=[],gate=rows.map(r=>Number(r[0]));
   const byRow=new Map(rows.map((r,i)=>[r,i]));
   for(const p of heads)for(const a of L.symbols){
     const row=tails.map(t=>ask(p+a+t)).join("");
     if(!byRow.has(row)){
       out.extraRow={prefix:p+a,row};out.reason="requires more than four states";return out;
     }
     next.push(byRow.get(row));
   }
   const f={n:4,next,gate};
   phase="recheck";
   for(const w of probes)ask(w);
   if(Array.from(ledger).some(([w,y])=>L.run(f,w)!==y)){
     out.reason="failed four-state replay";return out;
   }
   out.reason="expanded to four states";out.model=f;return out;
 }
 return {study};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=Expand;
