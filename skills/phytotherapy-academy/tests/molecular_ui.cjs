const fs=require('fs'), vm=require('vm'), assert=require('assert');
const html=fs.readFileSync(require('path').join(__dirname,'..','molecular.html'),'utf8');
const payload=html.match(/<script type="application\/json" id="payload">(.*?)<\/script>/s)[1];
const code=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
function el(tag){return {tag,children:[],textContent:'',className:'',value:'',append(...x){this.children.push(...x)},replaceChildren(){this.children=[]},setAttribute(k,v){this[k]=v},addEventListener(k,v){this[k]=v}}}
const ids=Object.fromEntries(['stats','list','search','detail','gsearch','edges','payload'].map(i=>[i,el('div')]));
ids.payload.textContent=payload;
const ctx={document:{getElementById:i=>ids[i],createElement:el,createTextNode:s=>({textContent:s})}};
vm.runInNewContext(code,ctx);
assert.equal(ids.list.children.length,6);
assert.equal(ids.stats.children.length,5);
ids.search.value='442793';ids.search.input();assert.equal(ids.list.children.length,1);
ids.list.children[0].onclick();assert.equal(ids.detail.children[0].textContent,'6-Gingerol');
ids.gsearch.value='CID:442793';ids.gsearch.input();assert(ids.edges.children.length>1);
ids.gsearch.value='NO_SUCH_THING_000';ids.gsearch.input();assert.equal(ids.edges.children.length,1);assert(ids.edges.children[0].textContent.startsWith('0 relaciones'));
console.log('Molecular UI logic PASS: search, selection, graph lookup, no-result behavior (DOM stub, no visual render)');
