// Use the same float32 tree inputs as scikit-learn.
function probabilities(forest, values, count) {
  const x = values.map((v,i)=>Math.fround(v*forest.scale[i]+forest.offset[i]));
  const p = Array(count).fill(0);
  for(const tree of forest.trees){
    let node = tree[0];
    while(typeof node[0]==='number') {
      node = tree[x[node[0]]<=node[1]?node[2]:node[3]];
    }
    for(const [i,w] of node) p[i]+=w;
  }
  return p.map(v=>v/forest.trees.length);
}
if(typeof module!=='undefined') module.exports=probabilities;

// Average over the same 64 background samples as the original Python app.
async function shapley(model,x,target,stale=()=>false) {
 const scores=[], features=model.features, weights=[1,6,15,20,15,6,1];
 let last=Date.now();
 for(let mask=0;mask<128;mask++){
   let total=0;
   for(const row of model.background){
     const sample=x.map((v,i)=>mask&(1<<i)?v:row[i]);
     total+=probabilities(model,sample,model.labels.length)[target];
   }
   scores.push(total/model.background.length);
   if(Date.now()-last>18){
     await new Promise(resolve=>setTimeout(resolve,0));
     if(stale())return null;
     last=Date.now();
   }
 }
 const contributions=features.map((name,i)=>{
   let delta=0;
   for(let mask=0;mask<128;mask++){
     if(mask&(1<<i))continue;
     const count=mask.toString(2).split('1').length-1;
     delta+=(scores[mask|(1<<i)]-scores[mask])/(7*weights[count]);
   }
   return [name,100*delta];
 }).sort((a,b)=>Math.abs(b[1])-Math.abs(a[1]));
 return [100*scores[0],contributions];
}
