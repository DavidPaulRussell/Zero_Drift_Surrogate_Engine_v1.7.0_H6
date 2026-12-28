"use strict";
// Formula -> shared graph of pairs of square-activation neurons -> signed linear output.
// Binary monomials are represented by bit masks. A mask of 0 denotes constant 1.
const seq=n=>Array.from({length:n},(_,i)=>i);
const bits=(x,n)=>seq(n).map(i=>(x>>i)&1);
const pop=x=>{let k=0;while(x){x&=x-1;k++}return k};
const demand=(ok,msg)=>{if(!ok)throw Error(msg)};
function polynomial(table){
  demand(table.length===8 && table.every(v=>v===0||v===1),"Eight binary outputs required");
  let weights=table.slice();
  for(const b of [1,2,4])for(let k=0;k<8;k++)if(k&b)weights[k]-=weights[k^b];
  return weights.flatMap((c,k)=>c?[[k,c]]:[]);
}
function formula(terms,vars){
  let s="";
  for(let [mask,c] of terms){
    if(!c)continue;
    let factors=vars.filter((_,i)=>mask&(1<<i));
    if(Math.abs(c)!==1||!factors.length)factors.unshift(String(Math.abs(c)));
    s+=(s?(c<0?" − ":" + "):c<0?"−":"")+factors.join("·");
  }
  return s||"0";
}
function compile(vars,outputs){
  const memo=new Map([[0,0],...vars.map((_,i)=>[1<<i,i+1])]);
  const pairs=[];
  function slot(mask){
    if(memo.has(mask))return memo.get(mask);
    const top=1<<(31-Math.clz32(mask)), left=slot(mask^top),right=slot(top);
    pairs.push({left,right,mask});let k=vars.length+pairs.length;memo.set(mask,k);
    return k;
  }
  let rows=outputs.map(terms=>terms.map(([mask,weight])=>{
    demand(Number.isInteger(mask)&&mask>=0&&mask<(1<<vars.length)&&Number.isInteger(weight)&&Math.abs(weight)<=16,"Invalid term");
    return [slot(mask),weight];
  }));
  return {vars,pairs,rows,neurons:2*pairs.length};
}
function evaluate(net,input){
  demand(input.length===net.vars.length&&input.every(x=>x===0||x===1),"Input must be binary");
  const state=[1,...input];
  for(let {left,right} of net.pairs){
    const a=state[left],b=state[right];
    const h1=(a+b)**2,h2=(a-b)**2;
    state.push((h1-h2)/4);
  }
  return net.rows.map(row=>row.reduce((s,[i,w])=>s+state[i]*w,0));
}
function direct(terms,mask){
  return terms.reduce((s,[m,w])=>s+((m&mask)===m?w:0),0);
}
const phrases=["is in","moves into","holds","contains","is beside","faces","leaves","releases"];
const names5=["m","a","b","c","d"],gateNames=["e","t","u"];
// Specification for generating labels and scoring held-out results only.
function teacherWrite(parent,[v,A,B]){
  if(v<2)parent[A]=B;
  else if(v<4)parent[B]=A;
  else if(v===6 && parent[A]===B)parent[A]=-1;
  else if(v===7 && parent[B]===A)parent[B]=-1;
}
function teacherRead(parent,start,u){
  if(!u||parent[start]<0)return parent[start];
  let x=start;
  for(let i=0;i<parent.length;i++){
    if(parent[x]<0)return x;
    x=parent[x];
  }
  return -2;
}
function address(i,j,A,B,m){
  return m+2*(i===A)+4*(i===B)+8*(j===A)+16*(j===B);
}
function localExamples(v){
  let samples=new Map(),count=0;
  for(let A=0;A<4;A++)for(let B=0;B<4;B++)if(A!==B)
    for(let i=0;i<4;i++)for(let before=-1;before<4;before++)if(before!==i){
      let p=Array(4).fill(-1);p[i]=before;
      teacherWrite(p,[v,A,B]);
      for(let j=0;j<4;j++){
        const m=+(before===j),x=address(i,j,A,B,m),delta=+(p[i]===j)-m;
        demand(!samples.has(x)||samples.get(x)===delta,"Inconsistent samples");samples.set(x,delta);count++;
      }
    }
  return {count,examples:[...samples]};
}
function menu(degree){
  const atoms=seq(32).filter(x=>pop(x)<=degree);
  const candidates=[[]];
  for(const i of atoms)for(const c of [1,-1])candidates.push([[i,c]]);
  for(const i of atoms)for(const j of atoms)if(i<j)
    for(const c of [1,-1])for(const d of [1,-1])candidates.push([[i,c],[j,d]]);
  return candidates;
}
function trainWriters(){
  const menus=[0,1,2,3].map(menu);
  return phrases.map((phrase,v)=>{
    const {count,examples}=localExamples(v);
    for(let degree=0;degree<=3;degree++){
      let exact=menus[degree].filter(t=>examples.every(([x,y])=>direct(t,x)===y));
      if(!exact.length)continue;
      const terms=[[1,1],...exact[0]],network=compile(names5,[terms]);
      for(let [x,y] of examples)demand(evaluate(network,bits(x,5))[0]===y+(x&1),"Writer check failed");
      return {phrase,degree,count,uniquePatterns:examples.length,exactFits:exact.length,
        text:formula(terms,names5),terms,network};
    }
    throw Error("No writer fit");
  });
}
function maps(n){
  return seq(n**n).map(k=>seq(n).map(i=>{let j=k%n;k=Math.floor(k/n);return i===j?-1:j;}));
}
// A request for a nonexistent edge is invalid. Stopping before any read gives unknown.
// Host tracks visitation, enforces the budget, and reports cycles independently of the gate.
function traceRead(parent,start,u,gate){
  let current=start,path=[start],seen=new Set(path);
  for(let k=0;k<=parent.length;k++){
    let next=parent[current],e=+(next>=0),t=+(k>0);
    const decision=gate(e,t,u);
    if(decision===0)return {answer:t?current:-1,path};
    if(decision!==1||!e)return {answer:-3,path};
    path.push(next);
    if(seen.has(next))return {answer:-2,path};
    seen.add(next);current=next;
  }
  return {answer:-3,path};
}
function trainReader(){
  let labels=[];
  for(let p of maps(3))for(let start=0;start<3;start++)for(let u of [0,1])
    labels.push({p,start,u,y:teacherRead(p,start,u)});
  const shallow=labels.filter(({p})=>p.filter(x=>x>=0).length<=1);
  const survivors=rows=>seq(256).filter(code=>rows.every(({p,start,u,y})=>
    traceRead(p,start,u,(e,t,b)=>(code>>(e+2*t+4*b))&1).answer===y));
  let first=survivors(shallow),final=survivors(labels);
  demand(final.length===1,"Read gate ambiguous");
  const table=bits(final[0],8),terms=polynomial(table),network=compile(gateNames,[terms]);
  for(let i=0;i<8;i++)demand(evaluate(network,bits(i,3))[0]===table[i],"Gate check failed");
  return {shallow:shallow.length,shortFits:first.length,training:labels.length,fullFits:final.length,
    table,terms,text:formula(terms,gateNames),network};
}
function train(){return {writers:trainWriters(),reader:trainReader()};}
function write(parent,event,model){
  const [v,A,B]=event,n=parent.length,net=model.writers[v].network,out=Array(n).fill(-1);
  demand(A!==B && A>=0 && B>=0 && A<n && B<n,"Bad event");
  for(let i=0;i<n;i++)for(let j=0;j<n;j++){
    let x=address(i,j,A,B,+(parent[i]===j));
    let val=evaluate(net,[x&1,(x>>1)&1,(x>>2)&1,(x>>3)&1,(x>>4)&1])[0];
    demand(val===0||val===1,"Nonbinary link");
    if(val){demand(out[i]===-1&&i!==j,"Invalid memory row");out[i]=j;}
  }
  return out;
}
function read(parent,start,u,model){
  return traceRead(parent,start,u,(e,t,b)=>evaluate(model.reader.network,[e,t,b])[0]);
}
function parse(text,key){
  demand(text.length<=6000,"Use at most 6,000 characters.");
  let lines=text.toLowerCase().split(/[.\n]/).map(l=>l.trim().replace(/\s+/g," ")).filter(Boolean);
  demand(lines.length>0 && lines.length<=64,"Enter 1 to 64 statements.");
  let names=[];
  function idx(s){
    demand(/^[a-z][a-z0-9_-]{0,19}$/.test(s),"Use single-word names of up to 20 characters.");
    if(!names.includes(s))names.push(s);
    demand(names.length<=16,"Use up to 16 names.");
    return names.indexOf(s);
  }
  let events=lines.map((line,k)=>{
    let w=line.split(" "),v=phrases.indexOf(w.slice(1,-1).join(" "));
    demand(v>=0,"Check the phrase in line "+(k+1)+".");
    let a=idx(w[0]),b=idx(w.at(-1));demand(a!==b,"Each statement needs two different names.");
    return [v,a,b];
  });
  const start=idx(key.trim().toLowerCase());
  return {names,events,start,lines};
}
function story(text,key,u,model){
  let {names,events,start,lines}=parse(text,key);
  let p=Array(names.length).fill(-1),history=[];
  for(let [k,event] of events.entries()){
    const after=write(p,event,model);
    let change=[];
    for(let i=0;i<p.length;i++)if(p[i]!==after[i])change.push(names[i]+" → "+(names[after[i]]??"unknown"));
    history.push({sentence:lines[k],effect:change.join(", ")||"No change",rule:model.writers[event[0]].text});
    p=after;
  }
  let {answer,path}=read(p,start,u,model);
  demand(answer>=-2,"Invalid read");
  return {history,path:path.map(x=>names[x]),answer:answer===-2?"Cycle":answer===-1?"Unknown":names[answer]};
}
function adder(){
  let sum=[],carry=[];
  for(let k=0;k<8;k++){sum.push(pop(k)%2);carry.push(+(pop(k)>=2));}
  const terms=[polynomial(sum),polynomial(carry)];
  const net=compile(["x","y","r"],terms);
  return {terms,net};
}
function add(a,b,net,width=8){
  demand(Number.isInteger(a)&&Number.isInteger(b)&&a>=0&&b>=0&&a<2**width&&b<2**width,"Inputs exceed the word width.");
  let carry=0,ans=0;
  for(let i=0;i<width;i++){
    let [digit,extra]=evaluate(net,[(a>>i)&1,(b>>i)&1,carry]);
    ans+=digit*2**i;carry=extra;
  }
  return ans+carry*2**width;
}
function benchmark(model){
  const results={writes:0,reads:0,cycles:0,unknown:0,stale:0,additions:0,functions:0,gateCases:0};
  for(let parent of maps(4))for(let A=0;A<4;A++)for(let B=0;B<4;B++)if(A!==B)
    for(let v=0;v<8;v++){
      let event=[v,A,B],expected=parent.slice();teacherWrite(expected,event);
      let actual=write(parent,event,model);
      demand(actual.every((p,i)=>p===expected[i]),"Edit mismatch");results.writes++;
      if(v===6&&parent[A]!==-1&&parent[A]!==B)results.stale++;
    }
  for(let p of maps(5))for(let i=0;i<5;i++)for(let u of [0,1]){
    let answer=read(p,i,u,model).answer;
    demand(answer===teacherRead(p,i,u),"Reader mismatch");results.reads++;
    if(answer===-2)results.cycles++;
    if(answer===-1)results.unknown++;
  }
  for(let code=0;code<256;code++){
    let table=bits(code,8),net=compile(["x","y","z"],[polynomial(table)]);
    for(let k=0;k<8;k++){
      demand(evaluate(net,bits(k,3))[0]===table[k],"Boolean compilation mismatch");
      results.gateCases++;
    }
    results.functions++;
  }
  let {net}=adder();
  for(let a=0;a<256;a++)for(let b=0;b<256;b++){
    demand(add(a,b,net)===a+b,"Adder mismatch");results.additions++;
  }
  return results;
}
// A small declarative polynomial language. No evaluation of source text.
function fromFormula(text){
  demand(typeof text==="string"&&text.length>0&&text.length<=200,"Enter a formula up to 200 characters long.");
  demand(!/\d\s+\d/.test(text),"Do not put spaces inside a number.");
  const s=text.toLowerCase().replace(/\s+/g,"").replaceAll("−","-").replaceAll("·","*");
  demand(/^[0-9xyz*+-]+$/.test(s),"Use x, y, z, integers, +, − and * only.");
  let terms=Array(8).fill(0);
  const parts=s.match(/[+-]?[^+-]+/g)||[];
  demand(parts.join("")===s,"Check addition and subtraction signs.");
  for(let part of parts){
    let factor=part[0]==="-"?-1:1,mask=0;
    let body=part.replace(/^[+-]/,"");
    let mon=body.match(/^(\d+)?([xyz]+)?$/);
    let fields=mon? [mon[1],...(mon[2]||"")].filter(Boolean):body.split("*");
    for(let v of fields){
      if(/^\d+$/.test(v)){
        demand(Number(v)<=16,"Use integer factors up to 16.");
        factor*=Number(v);demand(Math.abs(factor)<=16,"Coefficient magnitude exceeds 16.");
      }else{
        demand(/^[xyz]$/.test(v),"Separate factors with * (for example, 3*x*y).");
        const bit=1<<"xyz".indexOf(v);
        demand(!(mask&bit),"Use each variable once per product. This lab supports multilinear terms.");
        mask|=bit;
      }
    }
    terms[mask]+=factor;
  }
  demand(terms.every(c=>Math.abs(c)<=16),"Each combined coefficient must lie between −16 and 16.");
  let list=terms.flatMap((w,m)=>w?[[m,w]]:[]);
  return {formula:formula(list,["x","y","z"]),terms:list,net:compile(["x","y","z"],[list])};
}
function runFormula(spec,inputs){
  demand(inputs.length===3&&inputs.every(x=>Number.isInteger(x)&&Math.abs(x)<=32),"Enter integers between −32 and 32.");
  const val=[1,...inputs],labels=["1","x","y","z"],trace=[];
  for(let {left,right} of spec.net.pairs){
    const a=val[left],b=val[right],plus=(a+b)**2,minus=(a-b)**2;
    const name=labels[left]+labels[right],result=(plus-minus)/4;
    val.push(result);labels.push(name);
    trace.push(name+" = ("+plus+" − "+minus+") / 4 = "+result);
  }
  let answer=spec.net.rows[0].reduce((s,[idx,w])=>s+w*val[idx],0);
  return {answer,trace};
}

if(typeof module!=="undefined"&&module.exports)module.exports={fromFormula,runFormula,train,benchmark,parse,story,write,read,adder,add,compile,polynomial,evaluate,formula,teacherRead,teacherWrite};
