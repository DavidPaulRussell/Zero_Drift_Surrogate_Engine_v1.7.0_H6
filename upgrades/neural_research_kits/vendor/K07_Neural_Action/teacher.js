"use strict";
// Teacher and independent test labels. Implements whole-set operations and renders
// sentences from known roles. No part of this file is required by the fitted model.
const books=["atlas","beacon","cedar","delta","elm","fjord"];
const verbs=["copied","absorbed","supplemented","filtered","pruned","toggled"];
const cap=s=>s[0].toUpperCase()+s.slice(1);
const sentence=(u,v,verb,passive)=>passive?cap(v)+" was "+verb+" by "+cap(u)+".":cap(u)+" "+verb+" "+cap(v)+".";
function effect(board,u,v,verb,g=1){
 const next=Object.fromEntries(Object.entries(board).map(([name,a])=>[name,a.slice()]));
 if(!g)return next;
 const ids=row=>new Set(row.flatMap((bit,j)=>bit?[j]:[]));
 let A=ids(board[u]),B=ids(board[v]);
 switch(verb){
   case "copied":A=new Set(B);break;
   case "absorbed":for(const j of B)A.add(j);B.clear();break;
   case "supplemented":for(const j of A)B.add(j);break;
   case "filtered":for(const j of B)if(!A.has(j))B.delete(j);break;
   case "pruned":for(const j of A)B.delete(j);break;
   case "toggled":for(const j of A)if(B.has(j))B.delete(j);else B.add(j);break;
   default:throw Error("Bad teacher verb");
 }
 next[u]=board[u].map((_,j)=>Number(A.has(j)));
 next[v]=board[v].map((_,j)=>Number(B.has(j)));
 return next;
}
// Present three columns in two scenes. Each verb sees 00, 11 and one of 01/10
// per scene in semantic order. Only the first verb has a mixed pair of forms.
function lessons(link=true){
 const rows=[];
 for(let i=0;i<verbs.length;i++)for(let j=0;j<2;j++){
   const verb=verbs[i],form=i===0?(link?j:0):i%2;
   const [a,b]=books.slice(2*j,2*j+2),[u,v]=[a,b];
   const before={[a]:null,[b]:null};
   before[u]=[0,1,j];before[v]=[0,1,1-j];
   rows.push({text:sentence(u,v,verb,form),before,after:effect(before,u,v,verb)});
 }
 return rows;
}
function custom(verb,table){
 return [0,1].map(j=>{
   const a=[0,1,j],b=[0,1,1-j],z=a.map((x,k)=>table[2*x+b[k]]);
   return {text:sentence("atlas","beacon",verb,0),before:{atlas:a,beacon:b},after:{atlas:z.map(v=>v>>1),beacon:z.map(v=>v&1)}};
 });
}
function truth(h){
 let starts=0,r=0,removed=0,age=10;
 for(const e of h){
   age++;
   if(e==="L"&&!r){r=1;starts++;age=0;}
   if(e==="E"&&r){r=0;removed=1;}
 }
 return [r,+(starts>0),removed,+(starts>1),+(age<3)];
}
module.exports={books,verbs,cap,sentence,effect,lessons,custom,truth};
