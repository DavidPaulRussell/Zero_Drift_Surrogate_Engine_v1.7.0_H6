"use strict";
// Compile a learned finite controller into an arithmetic recurrent graph.
// Nodes are inputs, affine sums and squares. The evaluator does not read the controller.
const Network=(()=>{
 const check=(p,s)=>{if(!p)throw Error(s);};
 function compile(base,f){
   check(f&&Number.isInteger(f.n)&&f.n>=1&&f.n<=4,"No admissible controller");
   const {n,next,gate}=f;
   check(next.length===3*n&&next.every(i=>Number.isInteger(i)&&i>=0&&i<n),"Invalid successor");
   check(gate.length===n&&gate.every(x=>x===0||x===1),"Invalid readout");
   const nodes=base.nodes.slice(),out=base.out.slice(),names=base.names.slice();
   const bits=Math.ceil(Math.log2(n));
   const cache=new Map(nodes.map((row,i)=>[JSON.stringify(row),i]));
   function put(t){
     const k=JSON.stringify(t);
     if(!cache.has(k)){cache.set(k,nodes.length);nodes.push(t);}
     return cache.get(k);
   }
   function linear(b,...edges){
     const terms=new Map();
     for(const [i,a] of edges)if(a){
       if(nodes[i][0]==="linear"&&nodes[i].length===2)b+=nodes[i][1]*a;
       else terms.set(i,(terms.get(i)||0)+a);
     }
     const pairs=Array.from(terms).filter(([,a])=>a);
     if(b===0&&pairs.length===1&&pairs[0][1]===1)return pairs[0][0];
     return put(["linear",b,...pairs]);
   }
   const square=i=>put(["square",i]);
   function times(i,j){
     if(i>j)[i,j]=[j,i];
     if(nodes[i].length===2&&nodes[i][0]==="linear")return linear(0,[j,nodes[i][1]]);
     if(nodes[j].length===2&&nodes[j][0]==="linear")return linear(0,[i,nodes[j][1]]);
     const plus=square(linear(0,[i,1],[j,1])),minus=square(linear(0,[i,1],[j,-1]));
     return linear(0,[plus,0.25],[minus,-0.25]);
   }
   const h=Array.from({length:bits},(_,i)=>{names.push("h"+i);return put(["input","h"+i]);});
   // Interpolate an arbitrary column over the valid binary state codes.
   function column(v){
     const edges=[];
     if(n>=2)edges.push([h[0],v[1]-v[0]]);
     if(n>=3)edges.push([h[1],v[2]-v[0]]);
     if(n===4&&v[3]-v[2]-v[1]+v[0])edges.push([times(...h),v[3]-v[2]-v[1]+v[0]]);
     return linear(v[0],...edges);
   }
   const b=base.out[0],y=put(["input","Beacon.key"]),m=put(["input","Beacon.map"]);
   const delta=()=>linear(0,[y,1],[b,-1]),d=()=>square(delta());
   if(gate.some(Boolean))out[0]=linear(0,[b,1],[times(column(gate),delta()),1]);
   // m and d cannot both be one. Select each next bit from the learned columns.
   for(let bit=0;bit<bits;bit++){
     const channel=a=>gate.map((_,q)=>(next[3*q+a]>>bit)&1);
     const idle=channel(1),diff=a=>channel(a).map((v,i)=>v-idle[i]);
     const edges=[[column(idle),1]];
     if(diff(0).some(Boolean))edges.push([times(m,column(diff(0))),1]);
     if(diff(2).some(Boolean))edges.push([times(d(),column(diff(2))),1]);
     out.push(linear(0,...edges));
   }
   // Prune unused constants and simplification intermediates. Keep the entire old graph.
   const live=new Set();
   function visit(i){
     if(live.has(i))return;
     live.add(i);const t=nodes[i];
     if(t[0]==="square")visit(t[1]);
     if(t[0]==="linear")for(const [j] of t.slice(2))visit(j);
   }
   base.nodes.forEach((_,i)=>visit(i));out.forEach(visit);
   const ids=[],graph=[];
   nodes.forEach((t,i)=>{
     if(!live.has(i))return;
     ids[i]=graph.length;
     graph.push(t[0]==="input"?t:t[0]==="square"?["square",ids[t[1]]]:["linear",t[1],...t.slice(2).map(([j,c])=>[ids[j],c])]);
   });
   return {format:"equation-graph-12",initial:0,states:n,bits,names,nodes:graph,out:out.map(i=>ids[i]),baseCount:base.nodes.length};
 }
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
 return {compile,bind};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=Network;
