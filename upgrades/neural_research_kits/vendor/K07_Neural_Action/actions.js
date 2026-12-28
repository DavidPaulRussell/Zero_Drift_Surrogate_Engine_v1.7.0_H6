"use strict";
// Fit only from observed before and after rows. The two accepted sentence shapes
// are supplied. Neither a verb dictionary nor an orientation label is imported.
const Actions=(()=>{
 const range=n=>Array.from({length:n},(_,i)=>i);
 const check=(ok,m)=>{if(!ok)throw Error(m);};
 const binary=x=>x===0||x===1;
 function parse(text){
   check(typeof text==="string"&&text.length<=155,"Enter one short instruction.");
   const s=text.trim().toLowerCase().replace(/\.$/,"").split(/\s+/);
   check(s.every(w=>/^[a-z][a-z0-9]{0,23}$/.test(w)),"Use simple names and one verb.");
   const form=+(s.length===5&&s[1]==="was"&&s[3]==="by");
   check(form||s.length===3,"Use A verb B or A was verb by B.");
   const [a,b]=[s[0],s[s.length-1]],verb=s[1+form];
   check(![a,b,verb].some(w=>["was","by"].includes(w))&&a!==b,"Choose two different notebooks and one verb.");
   return {a,b,verb,form};
 }
 function validate(board){
   check(board&&typeof board==="object"&&!Array.isArray(board),"Expected a notebook map.");
   const names=Object.keys(board),n=board[names[0]]?.length;
   check(names.length>=2&&names.length<=64&&Number.isInteger(n)&&n>=1&&n<=1024,"Invalid board size.");
   for(const w of names)check(/^[a-z][a-z0-9]{0,23}$/.test(w)&&Array.isArray(board[w])&&board[w].length===n&&board[w].every(binary),"Use equal-length binary rows and lowercase names.");
   return n;
 }
 const oriented=(a,b,swap)=>swap?[b,a]:[a,b];
 function bind(text,board){
   const t=parse(text);
   check(Object.hasOwn(board,t.a)&&Object.hasOwn(board,t.b),"Notebook outside this board.");
   return t;
 }
 function infer(examples){
   check(Array.isArray(examples)&&examples.length,"No demonstrations.");
   const verbs=[...new Set(examples.map(e=>parse(e.text).verb))].sort();
   const fits=[];
   for(let flip of [0,1]){
     const tables=verbs.map(()=>[null,null,null,null]);let conflict=false;
     for(const {text,before,after} of examples){
       const d=validate(before),t=bind(text,before);
       check(d===validate(after)&&Object.keys(before).sort().join()===Object.keys(after).sort().join(),"Mismatched board sizes.");
       const [u,v]=oriented(t.a,t.b,t.form*flip);
       for(const k of Object.keys(before))if(k!==u&&k!==v)check(String(before[k])===String(after[k]),"A bystander changed.");
       const f=tables[verbs.indexOf(t.verb)];
       for(let j=0;j<d;j++){
         const id=2*before[u][j]+before[v][j],a=2*after[u][j]+after[v][j];
         if(f[id]!==null&&f[id]!==a)conflict=true;
         f[id]=a;
       }
     }
     if(!conflict){
       const missing=tables.flat().filter(v=>v===null).length;
       fits.push({verbs,flip,tables,missing});
     }
   }
   return fits;
 }
 function unique(examples){
   const fits=infer(examples);
   check(fits.length>0,"Inconsistent demonstrations.");
   check(fits.length===1&&!fits[0].missing,"Ambiguous or incomplete demonstrations.");
   return fits[0];
 }
 function coefficients(table){
   check(table.length===4&&table.every(x=>Number.isInteger(x)&&x>=0&&x<4),"Incomplete table.");
   return [1,0].map(k=>{
     const [a,b,c,d]=table.map(y=>(y>>k)&1);
     return [a,c-a,b-a,d-c-b+a];
   });
 }
 function poly(c){
   return c.reduce((s,v,i)=>{
     if(!v)return s;const z=["","x","y","xy"][i];
     return s+(v<0?(s?" − ":"−"):(s?" + ":""))+(Math.abs(v)===1&&z?"":Math.abs(v))+z;
   },"")||"0";
 }
 // Compile a single network for all verbs. A multiply costs two square activations.
 function compile(fit){
   const {verbs,flip,tables}=fit,coef=tables.map(coefficients);
   const nodes=[],put=v=>nodes.push(v)-1;
   const input=name=>put(["in",name]);
   const lin=(...edges)=>put(["lin",...edges.map(e=>Array.isArray(e)?e:[e,1]).filter(e=>e[1]!==0)]);
   const sq=x=>put(["sq",x]);
   const mul=(x,y)=>lin([sq(lin(x,y)),.25],[sq(lin(x,[y,-1])),-.25]);
   const swap=(x,y,h)=>{const delta=mul(h,lin(y,[x,-1]));return [lin(x,delta),lin(y,[delta,-1])];};
   const a=input("left"),b=input("right"),voice=input("form"),gate=input("gate"),hot=verbs.map(v=>input("verb."+v));
   const reverse=lin([voice,flip]),[x,y]=swap(a,b,reverse),xy=mul(x,y);
   const pair=[0,1].map(j=>{
     const weights=range(4).map(k=>lin(...hot.map((z,i)=>[z,coef[i][j][k]])));
     return lin(weights[0],mul(weights[1],x),mul(weights[2],y),mul(weights[3],xy));
   });
   const proposal=swap(...pair,reverse);
   const out=proposal.map((p,i)=>{
     const z=i?b:a;return lin(z,mul(gate,lin(p,[z,-1])));
   });
   return {verbs,flip,coef,nodes,roles:[x,y],pair,proposal,out};
 }
 function evaluate(net,a,b,verb,form,gate=1){
   check([a,b,form,gate].every(binary),"Expected binary inputs.");
   check(net.verbs.includes(verb),"Unknown verb. Choose a learned verb.");
   const input=[a,b,form,gate,...net.verbs.map(v=>+(v===verb))],z=[];let j=0;
   for(const row of net.nodes){
     switch(row[0]){
       case "in":z.push(input[j++]);break;
       case "lin":{let t=0;for(let h=1;h<row.length;h++)t+=z[row[h][0]]*row[h][1];z.push(t);break;}
       case "sq":z.push(z[row[1]]**2);break;
       default:throw Error("Unknown instruction.");
     }
   }
   const result={};
   for(const k of ["roles","pair","proposal","out"]){
     result[k]=net[k].map(i=>z[i]);check(result[k].every(binary),"Nonbinary activation at a readout.");
   }
   return result;
 }
 function run(net,board,text,gate=1){
   const d=validate(board),t=bind(text,board);
   const steps=range(d).map(i=>evaluate(net,board[t.a][i],board[t.b][i],t.verb,t.form,gate));
   const next=Object.fromEntries(Object.keys(board).map(w=>[w,board[w].slice()]));
   next[t.a]=steps.map(r=>r.out[0]);next[t.b]=steps.map(r=>r.out[1]);
   const [u,v]=oriented(t.a,t.b,net.flip*t.form);
   return {next,steps,t,u,v,coef:net.coef[net.verbs.indexOf(t.verb)],gate};
 }
 return {parse,bind,validate,infer,unique,coefficients,poly,compile,evaluate,run};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=Actions;
