"use strict";
// Runtime for a flat graph using only input, linear and square nodes.
const Runtime=(()=>{
 const check=(p,s)=>{if(!p)throw Error(s);};
 function bind(net){
   const {nodes,names,out,states,bits}=net;
   check(Number.isInteger(states)&&states>=1&&states<=4&&bits===Math.ceil(Math.log2(states)),"Bad state dimensions");
   check(out.length===12+bits&&names.length===out.length&&new Set(names).size===names.length,"Bad dimensions");
   const ops=nodes.map((t,i)=>{
     const valid=j=>Number.isInteger(j)&&j>=0&&j<i;
     if(t[0]==="input"&&names.includes(t[1]))return [0,names.indexOf(t[1])];
     if(t[0]==="square"&&valid(t[1]))return [1,t[1]];
     if(t[0]==="linear"&&Number.isFinite(t[1])&&t.slice(2).every(([j,c])=>valid(j)&&Number.isFinite(c)))return [2,t[1],t.slice(2)];
     throw Error("Invalid graph node "+i);
   });
   check(out.every(i=>Number.isInteger(i)&&i>=0&&i<nodes.length),"Bad output");
   return (state,board)=>{
     check(Number.isInteger(state)&&state>=0&&state<states,"Unknown state");
     check(Number.isInteger(board)&&board>=0&&board<4096,"Unknown board");
     const mask=(state<<12)|board,z=[];
     for(const [op,u,args] of ops){
       let a=op===0?(mask>>u)&1:op===1?z[u]**2:u;
       if(op===2)for(const [j,c] of args)a+=z[j]*c;
       z.push(a);
     }
     let v=0;out.forEach((id,i)=>{check(z[id]===0||z[id]===1,"Nonbinary result");v|=z[id]<<i;});
     check((v>>12)<states,"Invalid next state");
     return {board:v&4095,state:v>>12};
   };
 }
 return {bind};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=Runtime;
