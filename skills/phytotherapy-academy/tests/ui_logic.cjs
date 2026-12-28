// Offline logic smoke test with a minimal DOM stub; NOT a browser rendering test.
const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const html=fs.readFileSync(path.join(__dirname,'../atlas.html'),'utf8');
const payload=html.match(/<script type="application\/json" id="payload">([\s\S]*?)<\/script>/)[1];
const js=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
class Node {
 constructor(tag='div'){this.tagName=tag;this.children=[];this.dataset={};this.events={};this.attributes={};this.value='';this.textContent='';this.className='';this.hidden=false;this.checked=false;this.classList={toggle:(x,y)=>{this.active=y}};}
 append(...items){this.children.push(...items)}
 replaceChildren(...items){this.children=items}
 setAttribute(k,v){this.attributes[k]=v}
 addEventListener(k,cb){this.events[k]=cb}
 dispatch(k){this.events[k]?.()}
 querySelector(sel){if(sel==='input:checked')return flatten(this).find(n=>n.tagName==='input'&&n.checked)||null;throw Error(sel)}
 getContext(){return new Proxy({},{get:()=>()=>{},set:()=>true})}
}
function flatten(node){return [node,...node.children.flatMap(n=>typeof n==='string'?[]:flatten(n))]}
const ids=Object.fromEntries(['payload','stats','search','group','level','graphPlant','plants','count','detail','canvasHolder','network','edges','modules','quizArea','sourceList','atlas','graph','course','sources'].map(i=>[i,new Node()]));
ids.payload.textContent=payload;['atlas','graph','course','sources'].forEach(i=>ids[i].id=i);
const tabs=['atlas','graph','course','sources'].map(t=>{let b=new Node('button');b.dataset.tab=t;return b});
const doc={getElementById:id=>ids[id],createElement:t=>new Node(t),createTextNode:t=>t,querySelectorAll:s=>s==='.panel'?['atlas','graph','course','sources'].map(t=>ids[t]):tabs};
vm.runInNewContext(js,{document:doc,console});
assert.equal(ids.plants.children.length,10);
ids.search.value='Hibiscus sabdariffa';ids.search.dispatch('input');assert.equal(ids.plants.children.length,1);assert(flatten(ids.detail).some(n=>n.textContent==='Flor de Jamaica'));
ids.search.value='not found';ids.search.dispatch('input');assert.equal(ids.plants.children.length,0);
ids.search.value='';ids.level.value='C';ids.level.dispatch('change');assert.equal(ids.plants.children.length,1);
ids.level.value='';ids.level.dispatch('change');assert.equal(ids.plants.children.length,10);
ids.graphPlant.value='PL10';ids.graphPlant.dispatch('change');assert(ids.edges.children.length>0);
assert(flatten(ids.edges).some(n=>n.textContent==='Ciclosporina'));
const quiz=ids.quizArea.children[0];flatten(quiz).find(n=>n.tagName==='input'&&n.value===1).checked=true;flatten(quiz).find(n=>n.tagName==='button').dispatch('click');assert(flatten(quiz).some(n=>n.textContent.startsWith('Correcto.')));
assert.equal(ids.sourceList.children.length,37);
assert.equal(ids.modules.children.length,12);
console.log('UI logic smoke test: PASS (DOM stub; no rendering)');
