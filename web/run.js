let generation=0, output=null;
function cancelRun(){
 generation++;
 submitButton.removeAttribute('aria-busy');
 submitButton.disabled=!!pending;
}
function renderScores(){
 if(!output)return;
 const {items,base,effects}=output;
 answer.querySelectorAll('.match').forEach((card,i)=>{
   const item=items[i];
   card.hidden=!item;
   if(!item)return;
   const picture=card.querySelector('img');
   picture.src='static/crops/'+forest.labels[item.idx]+'.webp';
   picture.alt=tr(forest.names[item.idx]);
   card.querySelector('h3').textContent=picture.alt;
   card.querySelector('b').textContent=item.score.toFixed(1)+'%';
   card.querySelector('.meter i').style.width=item.score+'%';
 });
 const scoreFields=answer.querySelectorAll('details p b');
 scoreFields[0].textContent=base.toFixed(2)+'%';
 scoreFields[1].textContent=items[0].score.toFixed(2)+'%';
 const scale=Math.abs(effects[0][1])||1;
 answer.querySelectorAll('.effect').forEach((el,i)=>{
   const [key,weight]=effects[i],bar=el.querySelector('i');
   el.querySelector('span').textContent=tr(key);
   el.querySelector('b').textContent=(weight>=0?'+':'')+weight.toFixed(2);
   bar.className=weight<0?'neg':'pos';
   bar.style.width=(50*Math.abs(weight)/scale)+'%';
 });
}
form.addEventListener('submit',async e=>{
 e.preventDefault();
 if(pending||submitButton.disabled)return;
 const serial=++generation;
 const x=['Nitrogen','Phosporus','Potassium','Temperature','Humidity','Ph','Rainfall'].map(key=>form.elements.namedItem(key).valueAsNumber);
 if(!x.every(v=>Number.isFinite(v)&&Math.abs(v)<=1e9)){
   byId('notice').textContent=tr('Check the magnitude of your readings.');return;
 }
 answer.hidden=true;
 submitButton.disabled=true;
 submitButton.setAttribute('aria-busy','true');
 try{
   const items=probabilities(forest,x,forest.labels.length).map((p,idx)=>({idx,score:100*p})).filter(v=>v.score>0).sort((a,b)=>b.score-a.score).slice(0,3);
   const explanation=await shapley(forest,x,items[0].idx,()=>serial!==generation);
   if(!explanation||serial!==generation)return;
   output={items,base:explanation[0],effects:explanation[1]};
   const outside=forest.features.filter((key,i)=>x[i]<forest.lower[i]||x[i]>forest.upper[i]);
   byId('outlier').hidden=!outside.length;
   byId('outlier').dataset.fields=outside.join('|');
   byId('why').dataset.crop=forest.names[items[0].idx];
   answer.hidden=false;
   translate();
   answer.focus({preventScroll:true});
   answer.scrollIntoView({block:'start'});
 }catch(err){
   console.error(err);
   byId('notice').textContent=['Reload the page and try again.','पेज दोबारा लोड करें।','పేజీని మళ్లీ లోడ్ చేయండి.','صفحہ دوبارہ لوڈ کریں۔','பக்கத்தை மீண்டும் ஏற்றவும்.'][languages.indexOf(locale)];
 }finally{if(serial===generation)cancelRun()}
});
