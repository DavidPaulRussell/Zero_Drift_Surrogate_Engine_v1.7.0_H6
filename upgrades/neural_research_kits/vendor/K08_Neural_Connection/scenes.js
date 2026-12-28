"use strict";
// Provides a synthetic world. The fitting code has access to reset-and-observe only.
const Scenes=(()=>{
 const books=["Atlas","Beacon","Cedar","Delta"],items=["key","coin","map"];
 const names=items.flatMap(i=>books.map(b=>b+"."+i));
 function toMask(values,order=names){return order.reduce((n,k,j)=>n+(values[k]<<j),0);}
 function fromMask(mask,order=names){return Object.fromEntries(order.map((k,j)=>[k,(mask>>j)&1]));}
 const initial=toMask(Object.fromEntries(names.map(k=>[k,Number(k.startsWith("Beacon."))])));
 function experiment(mask,kind="standard"){
   const x=fromMask(mask),y={...x};
   const marker=kind==="coin"?"Delta.coin":"Beacon.map";
   if(x[marker])y["Atlas.key"]=x["Beacon.key"];
   if(x["Atlas.key"]&&!x["Delta.map"]){
     y["Cedar.coin"]=x["Beacon.coin"];y["Cedar.map"]=x["Beacon.map"];
   }
   if(kind==="toggle")y["Atlas.key"]=x["Atlas.key"]^x["Beacon.map"];
   // A deliberately chosen fifth-order exception, absent from the first training set.
   if(kind==="hidden"&&!x["Atlas.key"]&&x["Beacon.key"]&&!x["Cedar.key"]&&!x["Atlas.coin"]&&!x["Beacon.coin"])y["Atlas.coin"]=1;
   return toMask(y);
 }
 // The first eight boards tie a misleading coin to the map.
 const tied=Array.from({length:8},(_,i)=>(i&3)+((i>>2)*((1<<9)+(1<<7))));
 const split=2+(1<<9);
 return {books,items,names,initial,experiment,toMask,fromMask,tied,split};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=Scenes;
