"use strict";
// Specification used to generate demonstrations and independent test labels.
// The learner, circuit evaluator and browser's inference engine do not import this file.
const verbs=["places","tucks","moves","lists","erases","takes"];
const novel=["stashes","logs","retrieves","unlists","archives","purges"];
const prep=v=>["takes","retrieves","unlists","erases","purges"].includes(v)?"from":v==="moves"?"to":"in";
function action(verb,dest,item="key",when=null){return {verb,item,dest,when};}
function sentence({verb,item,dest,when:g}){
 return (g?"If the ["+g.item+"] is "+(g.s?"listed in":"in")+" ["+g.dest+"], ":"")+"Mira "+verb+" the ["+item+"] "+prep(verb)+" ["+dest+"].";
}
function oracle(state,e){
 const {verb:v,dest:d}=e;
 let place=state.place,records=new Set(state.records);
 switch(v){
   case "places":case "tucks":case "moves":case "stashes":place=d;break;
   case "lists":case "logs":records.add(d);break;
   case "takes":case "retrieves":if(place===d)place=null;break;
   case "erases":case "unlists":records.delete(d);break;
   case "archives":place=d;records.add(d);break;
   case "purges":if(place===d)place=null;records.delete(d);break;
   default:throw Error("Unknown reference action");
 }
 return {place,records};
}
function snapshots(verb){
 const sites=["north","south"];
 const show=x=>({place:sites.map(y=>+(x.place===y)),record:sites.map(y=>+x.records.has(y))});
 return {verb,observations:[null,"north","south"].map(t=>{
   const s={place:t,records:new Set(t?[t]:[])};
   return {before:show(s),after:show(oracle(s,action(verb,sites[0],"coin")))};
 })};
}
function reference(plan,cut=-1){
 const m=new Map(plan.items.map(x=>[x,{place:null,records:new Set()}]));
 return plan.steps.map((e,i)=>{
   const g=e.when,w=g&&m.get(g.item);
   const u=+(i!==cut&&(!g||(g.s?w.records.has(g.dest):w.place===g.dest)));
   if(u)m.set(e.item,oracle(m.get(e.item),e));
   const mat=plan.items.map(name=>plan.places.map(site=>[+(m.get(name).place===site),+m.get(name).records.has(site)]));
   return {m:mat,u};
 });
}
const hero=[
 action("places","pouch"),action("lists","atlas"),action("tucks","atlas"),
 action("moves","safe","key",{item:"key",s:1,dest:"atlas"}),action("erases","atlas")
].map(sentence).join("\n");
module.exports={verbs,novel,sentence,action,oracle,snapshots,reference,hero};
