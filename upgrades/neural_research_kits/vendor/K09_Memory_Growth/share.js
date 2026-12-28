"use strict";
// Search for a previous output wire that can replace one of two new state bits.
const Share=(()=>{
 const node=typeof module!=="undefined"&&module.exports;
 const R=node?require("./recurrent"):Recurrent,G=node?require("./graph"):Graph;
 function lower(net){
   if(net.bits!==2)return null;
   const step=R.bind(net),pairs=Array.from({length:12},()=>new Set([0]));
   for(let q=0;q<net.states;q++)for(let x=0;x<4096;x++){
     const y=step(q,x);
     for(let j=0;j<12;j++)pairs[j].add(2*y.state+((y.board>>j)&1));
   }
   for(let j=0;j<12;j++)for(const keep of [0,1]){
     const map=Array(4).fill(-1);let valid=true;
     for(const c of pairs[j]){
       const q=c>>1,idx=2*((q>>keep)&1)+(c&1);
       if(map[idx]!==-1&&map[idx]!==q){valid=false;break;}
       map[idx]=q;
     }
     if(!valid||map.some(q=>q<0))continue;
     return build(net,j,keep,map);
   }
   return null;
 }
 function build(net,slot,keep,map){
   const old=net.nodes,nodes=old.slice(0,net.baseCount),put=row=>nodes.push(row)-1;
   const names=net.names.slice(0,12).concat("last."+net.names[slot],"retained");
   const l=put(["input",names[12]]),r=put(["input",names[13]]);
   const lin=(edges,bias=0)=>put(["linear",bias,...edges.filter(e=>e[1])]);
   const sq=x=>put(["square",x]);
   const [a,b,c,d]=map.map(q=>(q>>(1-keep))&1);
   const cross=d-c-b+a;
   const edges=[[l,b-a],[r,c-a]];
   if(cross)edges.push([sq(lin([[l,1],[r,1]])),cross/4],[sq(lin([[l,1],[r,-1]])),-cross/4]);
   const decoded=lin(edges,a);
   const memo=new Map();
   function copy(i){
     if(i<net.baseCount)return i;
     if(memo.has(i))return memo.get(i);
     const t=old[i];let id;
     if(t[0]==="input")id=t[1]==="h"+keep?r:decoded;
     else if(t[0]==="square")id=sq(copy(t[1]));
     else id=lin(t.slice(2).map(([h,w])=>[copy(h),w]),t[1]);
     memo.set(i,id);return id;
   }
   const out=net.out.slice(0,12).map(copy);
   out.push(out[slot],copy(net.out[12+keep]));
   return {names,nodes,out,slot,keep,map,decoded,initial:0};
 }
 function bind(net){
   const f=G.bind(net);
   return function(q,mask){
     if(!Number.isInteger(q)||q<0||q>3||!Number.isInteger(mask)||mask<0||mask>4095)throw Error("Invalid input");
     const code=f((q<<12)|mask);
     return {board:code&4095,side:code>>12,state:net.map[code>>12]};
   };
 }
 return {lower,bind};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=Share;
