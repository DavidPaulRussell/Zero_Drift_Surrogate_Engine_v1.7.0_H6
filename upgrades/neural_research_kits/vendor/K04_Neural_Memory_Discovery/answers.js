"use strict";
// Teaching oracle: answer by reading a complete history from scratch.
// Bit 0 always reports the visible current listing. The other bits select optional questions.
const Answers=(()=>{
 const labels=["Listed now","Ever listed","Ever erased","Relisted","Recent start"];
 function scan(word,mask){
   const starts=[],clears=[];
   let listed=false;
   for(let i=0;i<word.length;i++){
     const event=word[i];
     if(event==="L"){
       if(!listed)starts.push(i);
       listed=true;
     }else if(event==="E"){
       if(listed)clears.push(i);
       listed=false;
     }else if(event!==".")throw Error("Expected L, E or .");
   }
   const y=[listed,starts.length>0,clears.length>0,starts.length>=2,starts.some(i=>i>=word.length-3)];
   return y.reduce((z,on,j)=>z+(on?1<<j:0),0)&(1|(mask<<1));
 }
 return {scan,labels};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=Answers;
