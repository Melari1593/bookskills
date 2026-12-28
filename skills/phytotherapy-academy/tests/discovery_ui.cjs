const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const root=path.join(__dirname,'..'),h=fs.readFileSync(path.join(root,'discovery.html'),'utf8'),payload=h.match(/<script type="application\/json" id="payload">(.*?)<\/script>/s)[1],code=h.match(/<script>\s*([\s\S]*?)<\/script>/)[1],ids={};
function elem(tag){let v='';return {tag,style:{},children:[],textContent:'',className:'',set id(i){ids[i]=this},get value(){return v},set value(x){v=String(x)},append(...x){this.children.push(...x);if(tag==='select'&&!v&&x[0]?.tag==='option')v=x[0].value},replaceChildren(...x){this.children=[];this.textContent='';this.append(...x)},addEventListener(k,f){this[k]=f},setAttribute(k,v){this[k]=v},querySelectorAll(sel){let walk=e=>[e,...(e.children||[]).flatMap(walk)];return this.children.flatMap(walk).filter(x=>x.tag==='input'&&(sel==='input'||x.checked))}}}
for(const m of h.matchAll(/<([a-z]+)[^>]*\sid="([^"]+)"[^>]*>/g)){ids[m[2]]=elem(m[1]);const v=m[0].match(/value="([^"]+)"/);if(v)ids[m[2]].value=v[1]}
ids.payload.textContent=payload;
const ctx={document:{getElementById:i=>ids[i],createElement:elem,createTextNode:t=>({textContent:t})}};
vm.createContext(ctx);vm.runInContext(code,ctx);


const expected=JSON.parse(fs.readFileSync(path.join(root,'data/discovery_results.json'))),d=JSON.parse(payload);
function compare(a,b){if(typeof b==='number')assert(Math.abs(a-b)<1e-8);else if(b&&typeof b==='object'){for(const k of Object.keys(b))compare(a[k],b[k]);}else assert.equal(a,b);}
for(const f of d.data.features){let r=vm.runInContext('featureResult('+JSON.stringify(f)+',S.compounds)',ctx);compare(r,expected.features.find(x=>x.id===f.id));}
for(const c of d.data.groups){let r=vm.runInContext('culture('+JSON.stringify(c)+')',ctx);compare(r,expected.cultures.find(x=>x.id===c.id));}
for(const h of d.data.screens){let r=vm.runInContext('screen('+JSON.stringify(h)+',L.controls)',ctx);compare(r,expected.screens.find(x=>x.id===h.id));}
for(const p of expected.similarities){let r=vm.runInContext('similarity(getFeature('+JSON.stringify(p.a)+'),getFeature('+JSON.stringify(p.b)+'))',ctx);compare(r,p.cosine);}
const flatten=e=>[e.textContent,...(e.children||[]).map(flatten)].join(' ');
assert(flatten(ids.massResult).includes('Luteolina'));assert(flatten(ids.massResult).includes('Kaempferol'));
ids.feature.value='FEAT-05';ids.feature.change();assert(flatten(ids.massResult).includes('QC insuficiente'));
ids.feature.value='FEAT-04';ids.feature.change();assert(flatten(ids.massResult).includes('sin candidato'));
ids.feature.value='FEAT-01';ids.feature.change();ids.mz.value='0';ids.mz.input();assert(ids.massResult.textContent.includes('no evaluada'));ids.massRun.click();assert(flatten(ids.massResult).includes('No evaluado'));
ids.specB.value='FEAT-03';ids.specB.change();assert(ids.specResult.textContent.includes('No evaluable'));
ids.hit.value='HIT-C';ids.hit.change();assert(flatten(ids.screenResult).includes('viabilidad reducida'));
ids.graphSearch.value='FEAT-01';ids.graphSearch.input();assert(ids.graphResults.children.length>1);
assert(ids.exerciseList.children.length===9);assert(ids.projects.children.length===3);
console.log('Discovery UI PASS: Python/JS parity on 5 features, 3 cultures, 4 screening cases, 10 similarities; invalid input, QC, graph.');
