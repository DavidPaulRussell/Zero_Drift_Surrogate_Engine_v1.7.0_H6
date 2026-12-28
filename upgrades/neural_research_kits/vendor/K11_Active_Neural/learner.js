"use strict";
// The learner has no teacher import. It sees only one observed bit per reset trial.
const Learner=(()=>{
  const symbols="M.K"; // map, neutral, unequal keys without map
  const trial=word=>Array.from(word,c=>{
    const a=symbols.indexOf(c);if(a<0)throw Error("Use M, . or K");return [512,0,2][a];
  });
  const range=n=>Array.from({length:n},(_,i)=>i);
  const bit=y=>{if(y!==0&&y!==1)throw Error("An answer must be 0 or 1");return y;};
  const run=(f,word)=>{
    if(!/^[M.K]*K$/.test(word))throw Error("End a test in K");
    let q=0;
    for(let i=0;i<word.length-1;i++)q=f.next[3*q+symbols.indexOf(word[i])];
    return f.gate[q];
  };
  function space(){
    const prefixes=[""],parent=[0],letter=[0];
    for(let i=0;prefixes[i].length<4;i++)for(let a=0;a<3;a++){
      const w=prefixes[i]+symbols[a];parent.push(i);letter.push(a);
      prefixes.push(w);
    }
    const tests=prefixes.map(w=>w+"K");
    const classes=[],seen=new Set(),states=[],raw=[];
    // Each table is an integer in base n. Reachable states must first appear
    // in breadth-first, M . K order. The skipped labelings add no behaviors.
    const path=new Uint8Array(prefixes.length);
    for(let n=1;n<=3;n++){
      const before=classes.length,count=n**(3*n);
      raw.push(count*2**n);
      for(let code=0;code<count;code++){
        const next=[];let v=code,high=0;
        for(let i=0;i<3*n;i++){
          const dest=v%n;v=Math.floor(v/n);
          if(Math.floor(i/3)>high||dest>high+1)break;
          next.push(dest);high=Math.max(dest,high);
        }
        if(next.length!==3*n||high!==n-1)continue;
        for(let i=1;i<path.length;i++)path[i]=next[3*path[parent[i]]+letter[i]];
        for(let read=0;read<2**n;read++){
          const gate=range(n).map(j=>(read>>j)&1);
          const answers=path.map(q=>gate[q]);
          const key=answers.join("");
          if(!seen.has(key)){seen.add(key);classes.push({n,next,gate,answers});}
        }
      }
      states.push(classes.length-before);
    }
    // Index the tests column-wise so one split is one scan.
    const cols=tests.map((_,j)=>Uint8Array.from(classes,f=>f.answers[j]));
    return {classes,tests,cols,all:range(classes.length),raw,states};
  }
  function counts(S,ids,j){
    const col=S.cols[j];if(!col)throw Error("Unknown probe");
    let yes=0;for(const id of ids)yes+=col[id];
    return [ids.length-yes,yes];
  }
  function best(S,ids,limit=5,policy='balance'){
    if(!Number.isInteger(limit)||limit<1||limit>5)throw Error("Expected a limit from 1 to 5");
    if(!['balance','cost','short'].includes(policy))throw Error("Unknown policy");
    let chosen=null,cost=ids.length,record=0;
    for(let j=0;j<S.tests.length&&S.tests[j].length<=limit;j++){
      const split=counts(S,ids,j),worst=Math.max(...split);
      if(worst===ids.length)continue;
      if(policy==='short')return {j,word:S.tests[j],split};
      if(policy==='cost'){
        const p=Math.min(...split)/ids.length;
        const gain=(-p*Math.log2(p)-(1-p)*Math.log2(1-p))/(1+S.tests[j].length);
        if(gain>record+1e-14){record=gain;chosen={j,word:S.tests[j],split};}
        if(record>=1/(1+S.tests[j].length)-1e-14)break;
      }else if(worst<cost){
        chosen={j,word:S.tests[j],split};cost=worst;
        if(2*cost<=ids.length+1)break;
      }
    }
    return chosen;
  }
  function observe(S,ids,j,y){
    bit(y);
    if(!S.cols[j])throw Error("Unknown test");
    return ids.filter(i=>S.cols[j][i]===y);
  }
  function model(S,id){
    const {n,next,gate}=S.classes[id];return {n,next:next.slice(),gate:gate.slice()};
  }
  function start(S){return {ids:S.all,log:[]};}
  function advance(S,s,j,y){
    const split=counts(S,s.ids,j),ids=observe(S,s.ids,j,y);
    const row={word:S.tests[j],split,answer:y,before:s.ids.length,after:ids.length};
    return {ids,log:s.log.concat(row)};
  }
  function session(S,answer,{limit=5,policy='balance',budget=Infinity,first=start(S)}={}){
    let s=first;
    if(!(budget===Infinity||Number.isInteger(budget)&&budget>=0))throw Error("Bad budget");
    while(s.ids.length>1&&s.log.length<budget){
      const q=best(S,s.ids,limit,policy);if(!q)break;
      s=advance(S,s,q.j,answer(q.word));
    }
    const left=s.ids.length,reason=left===0?"contradiction":left===1?"unique within family":s.log.length>=budget?"budget":"length limit";
    return {...s,reason,model:left===1?model(S,s.ids[0]):null};
  }
  // Return a replayable example on which two survivors disagree, if possible.
  function witness(S,ids){
    const q=best(S,ids);
    if(!q)return null;
    return {...q,models:[0,1].map(y=>model(S,ids.find(i=>S.cols[q.j][i]===y)))};
  }
  return {space,symbols,trial,run,counts,best,observe,model,start,advance,session,witness};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=Learner;
