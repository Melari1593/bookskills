const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const root=path.join(__dirname,'..'),h=fs.readFileSync(path.join(root,'lab.html'),'utf8'),payload=h.match(/<script type="application\/json" id="payload">(.*?)<\/script>/s)[1],code=h.match(/<script>\s*([\s\S]*?)<\/script>/)[1],ids={};
function elem(tag){let v='';return {tag,children:[],textContent:'',className:'',set id(i){ids[i]=this},get value(){return v},set value(x){v=String(x)},append(...x){this.children.push(...x);if(tag==='select'&&!v&&x[0]?.tag==='option')v=x[0].value},replaceChildren(...x){this.children=[];this.textContent='';this.append(...x)},addEventListener(k,f){this[k]=f},setAttribute(k,v){this[k]=v},querySelectorAll(sel){let walk=e=>[e,...(e.children||[]).flatMap(walk)];return this.children.flatMap(walk).filter(x=>x.tag==='input'&&(sel==='input'||x.checked))}}}
for(const m of h.matchAll(/<([a-z]+)[^>]*\sid="([^"]+)"[^>]*>/g)){ids[m[2]]=elem(m[1]);const v=m[0].match(/value="([^"]+)"/);if(v)ids[m[2]].value=v[1]}
ids.payload.textContent=payload;
const ctx={document:{getElementById:i=>ids[i],createElement:elem,createTextNode:t=>({textContent:t})}};
vm.createContext(ctx);vm.runInContext(code,ctx);
let fixtures=JSON.parse(fs.readFileSync(path.join(root,'data/lab_results.json'))),d=JSON.parse(payload).data;
for(const l of d.lots){let res=vm.runInContext('mass('+JSON.stringify(l)+')',ctx),exp=fixtures.find(x=>x.lot===l.id);for(const k of Object.keys(res)){if(typeof res[k]==='number')assert(Math.abs(res[k]-exp[k])<1e-9,k);else assert.equal(res[k],exp[k],k)}}
const flatten=e=>[e.textContent,...(e.children||[]).map(flatten)].join(' ');
assert(flatten(ids.massResult).includes('Rendimiento seco'));ids.excipient_g.value=10;ids.excipient_g.input();assert(ids.massResult.textContent.includes('Datos modificados'));ids.calculate.click();assert(flatten(ids.massResult).includes('30 g'));
ids.lot.value='LOT-B';ids.lot.change();assert(flatten(ids.massResult).includes('2,5 :1'));
ids.raw_g.value=0;ids.calculate.click();assert(flatten(ids.massResult).includes('No evaluado'));
ids.area.value=1200;ids.hRun.click();assert(ids.hResult.textContent.includes('fuera de intervalo'));
ids.area.value=510;ids.hRun.click();assert(ids.hResult.textContent.includes('50 mg/L'));
ids.front.value=0;ids.tRun.click();assert(ids.tResult.textContent.includes('No evaluado'));
ids.initial.value=0;ids.sRun.click();assert(ids.sResult.textContent.includes('No evaluado'));
for(const q of ids.qChecks.children)q.children[0].checked=true;ids.qChecks.children[0].children[0].change();assert(ids.qResult.textContent.includes('sin decisión de liberación'));
ids.graphSearch.value='LOT-A';ids.graphSearch.input();assert(ids.graphResults.children.length>1);ids.graphSearch.value='notfoundzz';ids.graphSearch.input();assert(flatten(ids.graphResults).includes('0 relaciones'));
ids.cert.value='COA-A';ids.cert.change();assert(ids.qResult.textContent.includes('1 faltantes'));ids.cert.value='COA-C';ids.cert.change();assert(ids.qResult.textContent.includes('0 faltantes'));assert(ids.qResult.textContent.includes('sin decisión'));assert.equal(ids.exercises.children.length,8);
console.log('Lab UI PASS: parity with Python for all 3 lots; input changes, invalid data, HPLC range, TLC, stability, quality and graph (DOM stub).');
