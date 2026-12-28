"use strict";
// The trainable machine. Syntax is given. Predicate-specific weights are learned.
const verbs = ["is in","moves into","holds","contains","is beside","faces"];
const zero = n => Array(n).fill(0);
function randomSource(seed){
  let z=seed>>>0;
  return () => { z=(Math.imul(1664525,z)+1013904223)>>>0; return z/4294967296; };
}
function parseStory(text, focus, hops){
  if(text.length>6000) throw Error("Use at most 6,000 characters.");
  const lines=text.trim().toLowerCase().split(/[.\n]+/).map(s=>s.trim().replace(/\s+/g," ")).filter(Boolean);
  if(!lines.length || lines.length>64) throw Error("Use 1 to 64 statements.");
  let names=[];
  function add(name){
    if(!/^[a-z][a-z0-9_-]{0,19}$/.test(name)) throw Error("Use single-word names beginning with a letter, up to 20 characters.");
    if(!names.includes(name)) names.push(name);
    if(names.length>8) throw Error("This experiment has eight name slots.");
    return names.indexOf(name);
  }
  let events=lines.map((s,k)=>{
    let words=s.split(" "), rel=words.slice(1,-1).join(" "), v=verbs.indexOf(rel);
    if(v<0) throw Error("Statement "+(k+1)+" needs two single-word names and a listed phrase.");
    let a=add(words[0]),b=add(words.at(-1));
    if(a===b) throw Error("Use two different names in statement "+(k+1)+".");
    return [v,a,b];
  });
  if(!Number.isInteger(hops) || hops<1 || hops>8) throw Error("Use 1 to 8 links.");
  let key=add(focus.toLowerCase().trim());
  return {events,names,key,hops,n:names.length,lines};
}
// Independent specification supplies final answer labels and checks proposed rules.
// It is never used to compute the neural answer.
function specStep(parent,[v,a,b]){
  if(v===0 || v===1) parent[a]=b;
  else if(v===2 || v===3) parent[b]=a;
  else if(v!==4 && v!==5) throw Error("Bad relation.");
}
function oracle(n,events,key,hops){
  const p=zero(n).fill(-1);
  for(let e of events) specStep(p,e);
  for(let i=0;i<hops && key>=0;i++) key=p[key];
  return key;
}
// Each query's target is a one-hot next name, or the zero vector for unknown.
// Training histories have length 1 or 2 and there is only one read per query.
function trainingData(){
  let events=[], rows=[];
  for(let v=0;v<6;v++)for(let a=0;a<3;a++)for(let b=0;b<3;b++)if(a!==b)events.push([v,a,b]);
  for(let prev of [null,...events]) for(let cur of events){
    let history=prev?[prev,cur]:[cur], [v,a,b]=cur;
    for(let i=0;i<3;i++){
      let answer=oracle(3,history,i,1);
      for(let j=0;j<3;j++){
        let first=-1;
        if(prev && prev[1]===i && prev[2]===j) first=prev[0]*5+3;
        if(prev && prev[2]===i && prev[1]===j) first=prev[0]*5+4;
        rows.push(first,5*v,i===a?1:i===b?2:0,i===a && j===b?3:i===b && j===a?4:0,+(j===answer));
      }
    }
  }
  return new Int16Array(rows);
}
function train(rank=2,seed=47,epochs=320){
  const data=trainingData(), rand=randomSource(seed), len=11*rank;
  const theta=zero(len).map(()=>.6*(rand()-.5)), m=zero(len), s=zero(len);
  let w=zero(30), curve=[], grad=zero(30), g=zero(len);
  let at=(v,k)=>v*rank+k, bt=(k,f)=>6*rank+k*5+f;
  for(let t=0;t<=epochs;t++){
    w.fill(0);grad.fill(0);g.fill(0);
    for(let v=0;v<6;v++)for(let f=0;f<5;f++)for(let k=0;k<rank;k++)
      w[v*5+f]+=theta[at(v,k)]*theta[bt(k,f)];
    // Two-step unrolled recurrence. Backpropagate through the first write too.
    let loss=0;
    for(let l=0;l<data.length;l+=5){
      let first=data[l],base=data[l+1],r=data[l+2],write=data[l+3];
      let old=first<0?0:w[first], scale=1+w[base]+(r?w[base+r]:0);
      let e=old*scale+(write?w[base+write]:0)-data[l+4];
      loss+=e*e;grad[base]+=old*e;
      if(r)grad[base+r]+=old*e;
      if(write)grad[base+write]+=e;
      if(first>=0)grad[first]+=scale*e;
    }
    loss/=data.length/5;
    if(t%20===0 || t===epochs)curve.push([t,loss]);
    if(t===epochs)break;
    for(let v=0;v<6;v++)for(let f=0;f<5;f++)for(let k=0;k<rank;k++){
      let u=at(v,k), h=bt(k,f), d=grad[v*5+f]*10/data.length;
      g[u]+=d*theta[h];g[h]+=d*theta[u];
    }
    for(let u=0;u<len;u++){
      m[u]=.9*m[u]+.1*g[u];s[u]=.999*s[u]+.001*g[u]*g[u];
      theta[u]-=.05*(m[u]/(1-.9**(t+1)))/(Math.sqrt(s[u]/(1-.999**(t+1)))+1e-8);
    }
  }
  const rounded=w.map(x=>Math.round(x)||0), error=Math.max(...w.map((x,k)=>Math.abs(x-rounded[k])));
  return {rank,seed,epochs,theta,w,rounded,curve,error};
}
function step(M,n,[v,a,b],W){
  const out=zero(n*n),p=5*v;
  for(let i=0;i<n;i++)for(let j=0;j<n;j++){
    const k=i*n+j;
    out[k]=M[k]*(1+W[p]+W[p+1]*(a===i)+W[p+2]*(b===i))
        +W[p+3]*(a===i && b===j)+W[p+4]*(b===i && a===j);
  }
  return out;
}
function readVector(M,n,q){
  let next=zero(n);
  for(let i=0;i<n;i++) for(let j=0;j<n;j++)next[j]+=q[i]*M[i*n+j];
  return next;
}
function simulate(scene,W){
  const {n,events,key,hops}=scene;
  let M=zero(n*n),q=zero(n), trace=[];q[key]=1;
  for(let e of events){M=step(M,n,e,W);trace.push(M);}
  let vectors=[q];
  for(let k=0;k<hops;k++){q=readVector(M,n,q);vectors.push(q);}
  return {M,trace,vectors,answer:decode(q)};
}
function decode(vec){
  let max=.5, answer=-1;
  for(let j=0;j<vec.length;j++)if(vec[j]>max){max=vec[j];answer=j;}
  return answer;
}
// Exhaustive four-name, local-row check. All rows are independent.
// Covers every equality pattern of a, b, row identity and its previous parent.
function verifyRows(W){
  if(W.length!==30 || W.some(c=>!Number.isSafeInteger(c) || Math.abs(c)>2))return {pass:false,count:0};
  let n=4,count=0;
  for(let v=0;v<6;v++)for(let a=0;a<n;a++)for(let b=0;b<n;b++)if(a!==b)
    for(let i=0;i<n;i++)for(let old=-1;old<n;old++)if(i!==old){
      const p=zero(n).fill(-1),M=zero(n*n);p[i]=old;if(old>=0)M[i*n+old]=1;
      let got=step(M,n,[v,a,b],W);specStep(p,[v,a,b]);
      for(let j=0;j<n;j++)if(got[i*n+j]!==+(p[i]===j)) return {pass:false,count,v,a,b,i,old,j};
      count++;
    }
  return {pass:true,count};
}
function admit(model){
  let checked=verifyRows(model.rounded);
  if(!Number.isFinite(model.error)||model.error>1e-5||!checked.pass)
    throw Error("Weight proposal rejected. The active law has not changed.");
  return checked;
}

// Lower learned integer coefficients to the U packet body described in MF 0.51.
// Layout M, g, f, r, q. Inputs one-hot verb, left, right, initial query.
function lower(scene,W){
  if(!verifyRows(W).pass)throw Error("Unverified coefficients.");
  const {n,key,hops,events}=scene;
  const N=n*n+4*n,P=6+3*n;
  const cell=(i,j)=>1+i*n+j, g=i=>1+n*n+i, f=i=>g(i)+n, r=i=>f(i)+n, q=i=>r(i)+n;
  const V=v=>N+1+v, A=i=>V(6+i), B=i=>A(n+i), S=i=>B(n+i);
  let rows=Array.from({length:N+n},()=>[]);
  function put(dst,a,b,c=1){if(c)rows[dst-1].push([a,b,c]);}
  for(let i=0;i<n;i++){
    for(let j=0;j<n;j++){
      const ij=cell(i,j);
      put(ij,0,ij); put(ij,g(i),ij); put(ij,f(i),B(j)); put(ij,r(i),A(j));
      put(q(j),ij,q(i));
    }
    for(let v=0;v<6;v++){
      let p=v*5;
      put(g(i),V(v),0,W[p]);put(g(i),V(v),A(i),W[p+1]);put(g(i),V(v),B(i),W[p+2]);
      put(f(i),V(v),A(i),W[p+3]);put(r(i),V(v),B(i),W[p+4]);
    }
    put(q(i),0,S(i));put(N+1+i,0,q(i));
  }
  let tape=[];
  for(let [v,a,b] of events){
    let t=zero(P);t[6+a]=1;t[6+n+b]=1;
    let begin=t.slice();begin[v]=1;tape.push(begin,t);
  }
  let init=zero(P);init[6+2*n+key]=1;tape.push(init);
  for(let k=0;k<hops;k++)tape.push(zero(P));
  const terms=rows.reduce((s,row)=>s+row.length,0);
  if(N>128||P>128||n>128||tape.length*n>8192||terms>32768||terms*tape.length>262144||rows.some(row=>row.length>4096))throw Error("U budget exceeded.");
  return {N,P,n,rows,tape,terms};
}
function packet(law){
  const {N,P,n,rows,tape}=law, pairs=arr=>arr.map(c=>c+" 1").join(" ");
  return ["U "+[N,P,n,tape.length].join(" "),...rows.map(row=>[row.length,...row.map(t=>t.join(" ")+" 1")].join(" ")),pairs(zero(N)),...tape.map(pairs)].join("\n")+"\n";
}
function execute(law){
  const {N,n,rows,tape}=law;
  let x=zero(N),out=[],states=[];
  const calc=(row,z)=>row.reduce((sum,[a,b,c])=>sum+c*z[a]*z[b],0);
  for(let input of tape){
    const z=[1,...x,...input];
    x=rows.slice(0,N).map(row=>calc(row,z));
    if(x.some(v=>!Number.isSafeInteger(v)||Math.abs(v)>1))throw Error("Integer invariant failed.");
    const post=[1,...x,...input];
    out.push(rows.slice(N).map(row=>calc(row,post)));states.push(x);
  }
  return {states,out,answer:decode(out.at(-1))};
}
function run(scene,model){
  admit(model);
  let law=lower(scene,model.rounded), result=execute(law);
  const direct=simulate(scene,model.rounded), {n,events,key,hops}=scene;
  const eq=(a,b)=>a.length===b.length && a.every((v,i)=>v===b[i]);
  for(let t=0;t<events.length;t++)
    if(!eq(direct.trace[t],result.states[2*t+1].slice(0,n*n)))throw Error("Write mismatch.");
  for(let k=0;k<=hops;k++)
    if(!eq(direct.vectors[k],result.out[2*events.length+k]))throw Error("Read mismatch.");
  if(result.answer!==oracle(n,events,key,hops))throw Error("Specification mismatch.");
  return {law,result,direct};
}
function suite(model,number=1200){
  const rnd=randomSource(2026),pick=n=>Math.floor(rnd()*n);
  let counts={}, small=train(1,model.seed),bad=model.rounded.slice();bad[1]=0;
  let mutated=verifyRows(bad),samples=[];
  if(mutated.pass)throw Error("Mutation survived.");
  // Arbitrary histories including cycles and missing links. Second half is
  // deliberately constructed to end in an answer, with corrections and distractors.
  for(let k=0;k<number;k++){
    let n=4+pick(5),hops=2+pick(n-2),key=pick(n),events=[],mode=k%2?"chain":"random";
    for(let t=0,L=3+pick(22);t<L;t++){
      let a=pick(n),b=pick(n-1);if(b>=a)b++;
      events.push([pick(6),a,b]);
    }
    if(mode==="chain"){
      let used=[key];
      while(used.length<=hops){let candidate=pick(n);if(!used.includes(candidate))used.push(candidate);}
      let changes=[];
      for(let i=0;i<hops;i++){
        let a=used[i],b=used[i+1],v=pick(4);
        changes.splice(pick(changes.length+1),0,v<2?[v,a,b]:[v,b,a]);
      }
      events.push(...changes,[4+pick(2),used[0],used[hops]]);
    }
    let scene={n,events,key,hops}, expected=oracle(n,events,key,hops);
    let out=run(scene,model), ans=out.result.answer;
    if(k<10)samples.push({scene,body:packet(out.law),out:out.result.out});
    for(let name of [mode,"all",expected===-1?"unknown":"known"]){
      let c=counts[name] ||= {cases:0,compiled:0,raw:0,rank1:0,blank:0};
      c.cases++;c.compiled+=+(ans===expected);c.raw+=+(simulate(scene,model.w).answer===expected);
      c.rank1+=+(simulate(scene,small.w).answer===expected);c.blank+=+(expected===-1);
    }
  }
  return {counts,mutated,samples};
}

// Exact partition by observational signatures. No helper uses learned answer labels.
// A row has n choices: blank, or any of the n-1 other names.
function partition(n){
  if(!Number.isInteger(n)||n<3||n>6)throw Error("Choose three to six names.");
  let now1=new Set(),now2=new Set(),later1=new Set(),later2=new Set();
  const total=n**n;
  for(let k=0;k<total;k++){
    let tmp=k, p=zero(n);
    for(let i=0;i<n;i++){
      let x=tmp%n;tmp=Math.floor(tmp/n);p[i]=x===i?-1:x;
    }
    let one="",two="";
    function observe(){
      one+=String(p[0]+1);
      two+=String(p[0]<0?0:p[p[0]]+1);
    }
    observe();now1.add(one);now2.add(two);
    for(let i=0;i<n;i++){
      let old=p[i];
      for(let j=0;j<n;j++)if(i!==j){p[i]=j;observe();}
      p[i]=old;
    }
    later1.add(one);later2.add(two);
  }
  return {n,total,now1:now1.size,now2:now2.size,later1:later1.size,later2:later2.size};
}

module.exports={train,admit,verifyRows,parseStory,packet,run,suite,partition,simulate,step,lower,execute};
