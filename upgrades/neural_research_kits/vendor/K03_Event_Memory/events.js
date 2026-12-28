"use strict";
// Every supplied observation concerns one item. Bits [0,1] refer to target and other.
// Neither inference nor compilation imports demonstration-generating operations.
const EventNet=(()=>{
 const demand=(ok,msg)=>{if(!ok)throw Error(msg);};
 const bit=x=>x===1||x===0, layers=["place","record"];
 const word=w=>/^[a-z]{1,24}$/.test(w);
 function validateRow(x){
   demand(x&&layers.every(k=>Array.isArray(x[k])&&x[k].length===2&&x[k].every(bit))&&x.place[0]+x.place[1]<=1,"Invalid snapshot.");
 }
 // Fit two truth tables and take the unique multilinear extension on binary inputs.
 function derive(observations){
   const tables=[[null,null,null,null],[null,null,null,null]];
   for(const {before,after} of observations){
     validateRow(before);validateRow(after);
     for(const [s,k] of layers.entries())for(let j=0;j<2;j++){
       const i=before[k][j]+2*(1-j),y=after[k][j];
       demand(tables[s][i]===null||tables[s][i]===y,"Contradictory transitions for the same input.");
       tables[s][i]=y;
     }
   }
   const candidates=2**tables.flat().filter(x=>x===null).length;
   const weights=candidates===1?tables.map(([a,b,c,d])=>[a,b-a,c-a,d-b-c+a]):null;
   return {candidates,tables,weights};
 }
 function physicalOK(table){
   // With at least three destinations, two non-target cells may be empty at once.
   // They must stay empty. If a non-target 1 survives, an empty target must not turn on.
   const [a,b,c]=table;
   return a===0&&b+c<=1;
 }
 function compile(observations){
   const {candidates,weights,tables}=derive(observations);
   demand(candidates===1,"Incomplete snapshots. "+candidates+" candidate rules remain.");
   demand(physicalOK(tables[0]),"This rule could put an item in two places. Try different snapshots.");
   let nodes=[];
   const add=node=>nodes.push(node)-1;
   const input=name=>add({op:"input",name});
   const linear=(indices,w,b=0)=>{
     const terms=indices.map((id,i)=>[id,w[i]]).filter(p=>p[1]!==0);
     if(!b&&terms.length===1&&terms[0][1]===1)return terms[0][0];
     return add({op:"linear",terms,b});
   };
   const square=id=>add({op:"square",id});
   const times=(x,y)=>linear([square(linear([x,y],[1,1])),square(linear([x,y],[1,-1]))],[.25,-.25]);
   const x=[input("place"),input("record")],t=input("target"),u=input("enabled");
   const out=weights.map(([a,b,c,d],s)=>{
     if(!a&&b===1&&!c&&!d)return x[s];
     const xt=d?times(x[s],t):null;
     const diff=linear([x[s],t,xt],[b-1,c,d],a);
     return linear([x[s],times(u,diff)],[1,1]);
   });
   return {weights,nodes,out};
 }
 function fire(graph,place,record,target,enabled){
   const inputs={place,record,target,enabled},v=[];
   demand(Object.values(inputs).every(bit),"Input outside the Boolean domain.");
   for(const n of graph.nodes){
     if(n.op==="input")v.push(inputs[n.name]);
     else if(n.op==="square")v.push(v[n.id]**2);
     else if(n.op==="linear")v.push(n.terms.reduce((z,[i,c])=>z+v[i]*c,n.b));
     else throw Error("Unknown circuit node.");
   }
   const result=graph.out.map(i=>v[i]);
   demand(result.every(bit),"Non-binary result.");return result;
 }
 function learn(data){
   const bank=Object.create(null);
   for(const {verb,observations} of data){
     demand(word(verb)&&!Object.hasOwn(bank,verb),"Invalid or duplicate verb.");
     bank[verb]=compile(observations);
   }
   return bank;
 }
 // The frame, guard language, order and addresses are given by the host.
 const noun="(?:the )?\\[([a-z][a-z0-9 _-]{0,30})\\]";
 const cond=new RegExp("^if "+noun+" is (listed in|in) "+noun+", (.+)$");
 const action=new RegExp("^[a-z]+ ([a-z]{1,24}) "+noun+" (?:in|into|to|from) "+noun+"$");
 function parse(text){
   demand(typeof text==="string"&&text.length<=6000,"Use at most 6,000 characters.");
   const lines=text.trim().split(/\r?\n/).map(s=>s.trim()).filter(Boolean);
   demand(lines.length>0&&lines.length<=30,"Use one to thirty nonempty lines.");
   const items=new Set(),places=new Set();
   const steps=lines.map((line,i)=>{
     let raw=line.toLowerCase().replace(/\s+/g," ").replace(/\.$/,""),when=null;
     const g=raw.match(cond);
     if(g){when={item:g[1].trim(),s:g[2]==="in"?0:1,dest:g[3].trim()};raw=g[4];items.add(when.item);places.add(when.dest);}
     const a=raw.match(action);
     demand(a,"Check the grammar on line "+(i+1)+". Example: Mira places the [key] in [atlas].");
     const e={line,verb:a[1],item:a[2].trim(),dest:a[3].trim(),when};
     items.add(e.item);places.add(e.dest);return e;
   });
   demand(items.size<=12&&places.size<=16,"Use at most 12 items and 16 destinations.");
   return {steps,items:[...items],places:[...places]};
 }
 const empty=p=>p.items.map(()=>p.places.map(()=>[0,0]));
 const clone=m=>m.map(row=>row.map(cell=>cell.slice()));
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const check=m=>demand(m.every(row=>row.every(c=>c.every(bit))&&row.reduce((n,c)=>n+c[0],0)<=1),"State invariant failed.");
 function gate(p,m,e){
   if(!e.when)return 1;
   const g=e.when;
   return m[p.items.indexOf(g.item)][p.places.indexOf(g.dest)][g.s];
 }
 function lookup(bank,e){return Object.hasOwn(bank,e.verb)?bank[e.verb]:null;}
 function run(p,bank,cut=-1,locked=null){
   let m=empty(p),trace=[];
   p.steps.forEach((e,i)=>{
     const net=lookup(bank,e),row=p.items.indexOf(e.item);
     const u=(!net||i===cut)?0:locked?locked[i].u:gate(p,m,e);
     let next=clone(m);
     if(net)next[row]=m[row].map((c,j)=>fire(net,c[0],c[1],+(p.places[j]===e.dest),u));
     check(next);
     trace.push({u,known:!!net,changed:!eq(m,next),m:next});m=next;
   });
   return trace;
 }
 // Propagate the difference between a factual run and one intervention.
 // Uses the fitted coefficients rather than evaluating the omitted branch's graph.
 function transport(p,bank,actual,cut){
   let delta=empty(p),f=empty(p),states=[];
   const plus=(a,d)=>a.map((r,i)=>r.map((c,j)=>c.map((v,s)=>v+d[i][j][s])));
   p.steps.forEach((e,i)=>{
     const net=lookup(bank,e),r=p.items.indexOf(e.item),u=actual[i].u;
     const alt=plus(f,delta),v=(!net||i===cut)?0:gate(p,alt,e);
     if(net)for(let j=0;j<p.places.length;j++){
       const t=+(p.places[j]===e.dest);
       for(let s=0;s<2;s++){
         const [a,b,c,d]=net.weights[s],A=b+d*t,B=a+c*t;
         delta[r][j][s]=(1+u*(A-1))*delta[r][j][s]+(v-u)*((A-1)*alt[r][j][s]+B);
       }
     }
     f=actual[i].m;
     const m=plus(f,delta);check(m);states.push({u:v,m});
   });
   return states;
 }
 function compare(p,bank,cut){
   demand(Number.isInteger(cut)&&cut>=0&&cut<p.steps.length,"Choose one event to omit.");
   const actual=run(p,bank),alt=run(p,bank,cut),pred=transport(p,bank,actual,cut),fixed=run(p,bank,cut,actual);
   for(let i=0;i<actual.length;i++)demand(eq(pred[i].m,alt[i].m)&&pred[i].u===alt[i].u,"Difference calculation disagrees with replay.");
   return {actual,alt,fixed,pred};
 }
 function answer(p,m,item){
   const i=p.items.indexOf(item);demand(i>=0,"Unknown item.");
   return [0,1].map(s=>p.places.filter((_,k)=>m[i][k][s]));
 }
 return {derive,compile,fire,learn,parse,empty,run,transport,answer,compare,eq};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=EventNet;
