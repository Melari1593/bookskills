const fs=require('fs'),vm=require('vm'),assert=require('assert');
const html=fs.readFileSync(require('path').join(__dirname,'..','safety.html'),'utf8');
const payload=html.match(/<script type="application\/json" id="payload">(.*?)<\/script>/s)[1],code=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
function el(tag){return {tag,children:[],style:{},textContent:'',className:'',value:'',append(...x){this.children.push(...x);if(this.tag==='select'&&this.value===''&&x[0]?.tag==='option')this.value=x[0].value},replaceChildren(...x){this.children=[];this.value=this.tag==='select'?'':this.value;this.append(...x)},setAttribute(k,v){this[k]=v},addEventListener(k,v){this[k]=v},querySelectorAll(sel){const walk=e=>[e,...(e.children||[]).flatMap(walk)];return this.children.flatMap(walk).filter(x=>x.tag==='input'&&(sel==='input'||x.checked))}}}
const names=['payload','stats','disclaimer','caseSelect','plant','prep','drugs','age','contexts','run','result','filter','rules','pvContent','pvLinks','sources','graphSearch','graphResults'];
const ids=Object.fromEntries(names.map(i=>[i,el(['caseSelect','plant','prep'].includes(i)?'select':'div')]));
ids.payload.textContent=payload;
const ctx={document:{getElementById:i=>ids[i],createElement:el,createTextNode:s=>({textContent:s})}};
vm.createContext(ctx);vm.runInContext(code,ctx);
const dataset=JSON.parse(payload);
for(const c of dataset.safety.cases){const result=vm.runInContext('screen('+[c.plant,c.prep,c.drugs,c.contexts,null].map(x=>JSON.stringify(x)).join(',')+')',ctx);assert.equal(JSON.stringify([...result.matches].map(x=>x.id).sort()),JSON.stringify(c.expected.sort()))}
ids.caseSelect.value='CASO-01';ids.caseSelect.change();assert(ids.result.children.some(x=>x.tag==='article'));
ids.filter.value='jengibre';ids.filter.input();assert(ids.rules.children.length>1);
ids.graphSearch.value='SAFE-R01';ids.graphSearch.input();assert(ids.graphResults.children.length>1);
ids.graphSearch.value='no_such_term_88';ids.graphSearch.input();assert.equal(ids.graphResults.children.length,1);assert(ids.graphResults.children[0].textContent.startsWith('0 relaciones'));
assert.equal(ids.stats.children.length,6);assert(ids.pvContent.children.length>4);
console.log('Safety UI PASS: 7 simulated cases, catalog, graph, PV card (DOM stub; no visual rendering).');
ids.caseSelect.value='CASO-01';ids.caseSelect.change();
const allText=e=>[e.textContent,...(e.children||[]).map(allText)].join(' ');
assert(allText(ids.result).includes('SAFE-R01'));
ids.plant.value='PL01';ids.plant.change();assert(allText(ids.result).includes('NO EVALUADO'));assert(!allText(ids.result).includes('SAFE-R01'));
ids.run.click();assert(allText(ids.result).includes('NO EVALUADO'));
ids.caseSelect.value='CASO-01';ids.caseSelect.change();ids.drugs.value='medicamento inventado';ids.drugs.input();assert(allText(ids.result).includes('NO EVALUADO'));ids.run.click();assert(allText(ids.result).includes('No reconocidos'));assert(!allText(ids.result).includes('SAFE-R01'));
console.log('Safety stale-result regression PASS.');
