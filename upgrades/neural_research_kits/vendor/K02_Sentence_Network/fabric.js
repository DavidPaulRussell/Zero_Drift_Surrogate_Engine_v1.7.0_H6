"use strict";
// Experiment 03. Text selects a formula whose state-dependent factors change memory.
// The training generator and the reference model are separate from the inference path.
const idx=n=>Array.from({length:n},(_,i)=>i);
const zeros=n=>Array(n).fill(0);
const check=(ok,msg)=>{if(!ok) throw Error(msg);};
const modes=["assert","possible","withdraw"];
const routeName=k=>k===null?"abstain":k===6?"no change":modes[k%3]+(k>=3?" / reverse":" / forward");
const product=(x,y)=>((x+y)**2-(x-y)**2)/4;
const blank=n=>({C:idx(n).map(()=>zeros(n)),P:idx(n).map(()=>zeros(n))});
const copy=M=>({C:M.C.map(a=>a.slice()),P:M.P.map(a=>a.slice())});
const same=(x,y)=>JSON.stringify(x)===JSON.stringify(y);
const basis=(n,i)=>idx(n).map(j=>+(i===j));
const dot=(x,y)=>x.reduce((s,v,i)=>s+product(v,y[i]),0);
const readRow=(A,k)=>idx(k.length).map(j=>k.reduce((s,b,i)=>s+product(b,A[i][j]),0));
function valid(M){
  const n=M.C.length;
  return M.P.length===n && M.C.every((c,i)=>c.length===n && M.P[i].length===n &&
    c.reduce((a,b)=>a+b,0)<=1 && c.every((v,j)=>{const p=M.P[i][j];return (p===0||p===1)&&(v===0||v===1)&&v+p<=1&&(i!==j||v+p===0);}));
}
// Network input is a six-component one-hot operation and two different names.
// State generation uses square-activation pairs and a final linear combination.
// L and R contain the name vectors in order of mention.
function generate(M,L,R,gate){
  const n=M.C.length;
  check(valid(M)&&Number.isInteger(L)&&Number.isInteger(R)&&L!==R&&L>=0&&R>=0&&L<n&&R<n,"Bad state or name");
  check(gate.length===6 && gate.every(x=>x===0||x===1) && gate.reduce((s,x)=>s+x,0)===1,"Bad gate");
  let [a,p,r,b,h,s]=gate,forward=a+p+r,reverse=b+h+s;
  const c=a+b,m=p+h,t=r+s,l=basis(n,L),w=basis(n,R);
  let k=idx(n).map(i=>product(forward,l[i])+product(reverse,w[i]));
  let v=idx(n).map(i=>product(forward,w[i])+product(reverse,l[i]));
  const oldC=readRow(M.C,k),oldP=readRow(M.P,k);
  const zC=dot(oldC,v),zP=dot(oldP,v);
  const gamma=product(m,product(1-zC,1-zP))-product(t,zP);
  const dC=idx(n).map(j=>product(c,v[j]-oldC[j])-product(product(t,zC),v[j]));
  const dP=idx(n).map(j=>product(gamma,v[j])-product(c,oldP[j]));
  return {k,v,dC,dP,zC,zP,row:k.indexOf(1),col:v.indexOf(1),rank:+[...dC,...dP].some(x=>x!==0)};
}
function commit(M,update){
  let next=copy(M);
  const {row,dC,dP}=update;
  next.C[row]=next.C[row].map((x,j)=>x+dC[j]);
  next.P[row]=next.P[row].map((x,j)=>x+dP[j]);
  check(valid(next),"Update rejected by state invariants");
  return next;
}
function dense(M,update){
  let next=copy(M);
  const {k,dC,dP}=update;
  for(let i of idx(k.length))for(let j of idx(k.length)){
    next.C[i][j]+=product(k[i],dC[j]);next.P[i][j]+=product(k[i],dP[j]);
  }
  return next;
}
// Domain authors supply examples, variables and a finite repertoire.
// These functions supply the observed data or check results. Never called by classify/step.
function reference(M,L,R,label){
  const Y=copy(M);
  if(label===6)return Y;
  const [i,j]=label<3?[L,R]:[R,L];
  switch(label%3){
    case 0:Y.C[i].fill(0);Y.C[i][j]=1;Y.P[i].fill(0);break;
    case 1:if(!Y.C[i][j])Y.P[i][j]=1;break;
    case 2:Y.C[i][j]=0;Y.P[i][j]=0;break;
  }
  return Y;
}
function probes(){
  let empty=blank(2),ab=blank(2),ba=blank(2);ab.C[0][1]=1;ba.C[1][0]=1;
  return [empty,ab,ba];
}
function examples(phrase,label){
  const before=probes();
  return {phrase,before,after:before.map(x=>reference(x,0,1,label))};
}
function identify(example,count=3){
  const {before,after}=example;
  return idx(7).filter(r=>before.slice(0,count).every((m,j)=>{
    if(r===6)return same(m,after[j]);
    return same(commit(m,generate(m,0,1,basis(6,r))),after[j]);
  }));
}
// Named boundaries and "is" are given. Unknown material cannot be silently discarded.
function normal(s){return s.trim().toLowerCase().replace(/\s+/g," ");}
function parseLine(raw){
  check(raw.length<=240,"Sentence too long");
  let m=normal(raw).match(/^(?:the )?\[([a-z][a-z0-9 _-]{0,31})\] is ([a-z]+(?: [a-z]+){0,9}) \[([a-z][a-z0-9 _-]{0,31})\]\.?$/);
  check(m,"Use [item] is … [container] with two bracketed names");
  let phrase=m[2].replace(/ the$/,""),A=m[1].trim(),B=m[3].trim();
  check(A!==B,"Choose two distinct names");return {A,B,phrase};
}
function render(phrase,A="key",B="pouch"){return "The ["+A+"] is "+phrase+" the ["+B+"].";}
// Tokens are one-hot. Full-segment coincidence is a thresholded dot product.
// The learned exemplars determine the input weights. A template of length 0 is the empty prefix.
function detect(template,span){
  if(template.length!==span.length)return 0;
  let sum=0;
  for(let j=0;j<span.length;j++)sum+=+(template[j]===span[j]);
  return +(sum===span.length);
}
function makeEncoder(training){
  let dir=new Map(),effect=new Map([["",0]]),seen=new Map();
  let labels=training.map(ex=>{
    const choices=identify(ex);
    check(choices.length===1 && choices[0]<6,"Missing or ambiguous demonstration");
    check(/^[a-z]+(?: [a-z]+){0,9}$/.test(ex.phrase),"Invalid demonstration text");
    return [ex.phrase,choices[0]];
  });
  for(let [text,k] of labels){
    check(!seen.has(text)||seen.get(text)===k,"Inconsistent evidence");seen.set(text,k);
    if(k%3===0)dir.set(text,+(k>=3));
  }
  // Assumption: asserted forms give bare relation spans. Others prepend a qualifier.
  // Disambiguate by the longest recognized assertion suffix of matching direction.
  for(let [text,k] of labels)if(k%3!==0){
    let matches=[...dir].filter(([phrase,d])=>text.endsWith(" "+phrase)&&d===+(k>=3))
        .sort((a,b)=>b[0].length-a[0].length);
    check(matches.length>0,"Teach the unqualified relation first");
    let prefix=text.slice(0,-matches[0][0].length-1);
    check(!effect.has(prefix)||effect.get(prefix)===k%3,"Inconsistent modifier");effect.set(prefix,k%3);
  }
  const proto=map=>[...map].map(([text,value])=>({text,tokens:text?text.split(" "):[],value}));
  const encoder={relations:proto(dir),qualifiers:proto(effect),observed:[...seen]};
  for(let [text,k] of labels)check(classify(text,encoder).label===k,"Training collision detected");
  return encoder;
}
function classify(phrase,enc){
  const tokens=phrase.split(" "),matches=[];
  for(let split=0;split<tokens.length;split++){
    const q=enc.qualifiers.filter(f=>detect(f.tokens,tokens.slice(0,split)));
    const r=enc.relations.filter(f=>detect(f.tokens,tokens.slice(split)));
    if(q.length&&r.length)matches.push({qualifier:q[0],relation:r[0]});
  }
  if(matches.length!==1)return {label:null,reason:matches.length?"Ambiguous word boundary":"Unlearned wording",matches:matches.length};
  const {qualifier,relation}=matches[0];
  const D=basis(2,relation.value),E=basis(3,qualifier.value);
  const gate=D.flatMap(x=>E.map(y=>product(x,y)));
  return {label:gate.indexOf(1),gate,D,E,relation:relation.text,qualifier:qualifier.text};
}
function step(M,L,R,phrase,encoder){
  let route=classify(phrase,encoder);
  if(route.label===null)return {next:M,route,update:null};
  const update=generate(M,L,R,route.gate);
  return {route,update,next:commit(M,update)};
}
function corpus(){
  const rel=["in","inside","within","held by","carried by","stored in","packed in","kept inside",
    "holding","carrying","storing","containing","housing","enclosing","transporting","home to"];
  const qual=["","possibly","perhaps","probably","no longer","not","currently not"];
  let train=[],test=[];
  qual.forEach((q,i)=>rel.forEach((r,j)=>{
    let phrase=normal(q+" "+r),label=(j>=8?3:0)+(i===0?0:i<4?1:2);
    let include=(i===0||j===(i-1)||(i>=4&&j===8+(i-4)));
    if(include)train.push(examples(phrase,label));
    else test.push({phrase,label});
  }));
  return {train,test};
}
function teach(encoder,word,reverse){
  word=normal(word);
  check(/^[a-z]+(?: [a-z]+){0,2}$/.test(word)&&!word.endsWith(" the") && word!=="the","Enter 1 to 3 simple words");
  check(!encoder.relations.some(w=>w.text===word),"Already taught");
  check(encoder.relations.length<32,"Teaching limit reached");
  // One empty-state observation identifies an affirmative operator.
  const before=blank(2),after=blank(2);after.C[+reverse][1-(+reverse)]=1;
  const ids=identify({before:[before],after:[after]},1);
  check(ids.length===1&&ids[0]%3===0,"Unclear demonstration");
  const next={...encoder,relations:[...encoder.relations,{text:word,tokens:word.split(" "),value:+(ids[0]>=3)}],
    observed:[...encoder.observed,[word,ids[0]]]};
  for(let p of next.relations)for(let q of next.qualifiers){
    let phrase=normal(q.text+" "+p.text);
    check(classify(phrase,next).label===p.value*3+q.value,"This teaching conflicts with an existing interpretation");
  }
  return next;
}
function tell(text,encoder,inventory=null){
  const lines=text.trim().split(/\r?\n/).filter(s=>s.trim());
  check(lines.length>0&&lines.length<=40 && text.length<=6000,"Enter 1 to 40 lines");
  const parsed=lines.map(raw=>{try{return {...parseLine(raw),raw};}catch(e){return {raw,reason:e.message};}});
  const names=[...new Set(parsed.filter(p=>!p.reason).flatMap(p=>[p.A,p.B]))];
  check(names.length<=16,"Use at most 16 different names");
  let memory=blank(names.length),trace=[];
  for(let row of parsed){
    if(row.reason){trace.push({...row,route:{label:null,reason:row.reason},next:memory});continue;}
    if(inventory!==null && (!inventory.has(row.A)||!inventory.has(row.B))){
      trace.push({...row,route:{label:null,reason:"Name outside the supplied inventory"},next:memory});continue;
    }
    let ev=step(memory,names.indexOf(row.A),names.indexOf(row.B),row.phrase,encoder);
    trace.push({...row,...ev});memory=ev.next;
  }
  return {names,trace,memory};
}
// Learned read formula from Experiment 02, reused as a fixed component here.
function inspect(M,names,start,u=1){
  let x=names.indexOf(normal(start)),path=[],seen=new Set();
  if(x<0)return {path:[],answer:"Unknown",possible:[]};
  const possible=names.filter((_,i)=>M.P[x][i]);
  while(!seen.has(x)){
    seen.add(x);path.push(names[x]);
    let j=M.C[x].indexOf(1),e=+(j>=0),t=+(path.length>1);
    let follow=e-product(e,t)+product(product(e,t),u);
    if(!follow)return {path,answer:t?names[x]:"Unknown",possible};
    x=j;
  }
  return {path:[...path,names[x]],answer:"Cycle",possible};
}
if(typeof module!=="undefined"&&module.exports)module.exports={normal,idx,basis,blank,copy,product,dense,valid,same,generate,commit,reference,examples,identify,parseLine,render,makeEncoder,classify,step,corpus,teach,tell,inspect,routeName};
