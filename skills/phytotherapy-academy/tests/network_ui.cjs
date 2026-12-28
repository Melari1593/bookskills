const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const root=path.join(__dirname,'..'),h=fs.readFileSync(path.join(root,'network.html'),'utf8'),payload=h.match(/<script type="application\/json" id="payload">(.*?)<\/script>/s)[1],code=h.match(/<script>\s*([\s\S]*?)<\/script>/)[1],ids={};
function elem(tag){let v='';return {tag,children:[],textContent:'',className:'',set id(i){ids[i]=this},get value(){return v},set value(x){v=String(x)},append(...x){this.children.push(...x);if(tag==='select'&&!v&&x[0]?.tag==='option')v=x[0].value},replaceChildren(...x){this.children=[];this.textContent='';this.append(...x)},addEventListener(k,f){this[k]=f},setAttribute(k,v){this[k]=v},querySelectorAll(sel){let walk=e=>[e,...(e.children||[]).flatMap(walk)];return this.children.flatMap(walk).filter(x=>x.tag==='input'&&(sel==='input'||x.checked))}}}
for(const m of h.matchAll(/<([a-z]+)[^>]*\sid="([^"]+)"[^>]*>/g)){ids[m[2]]=elem(m[1]);const v=m[0].match(/value="([^"]+)"/);if(v)ids[m[2]].value=v[1]}
ids.payload.textContent=payload;
const ctx={document:{getElementById:i=>ids[i],createElement:elem,createTextNode:t=>({textContent:t})}};
vm.createContext(ctx);vm.runInContext(code,ctx);

const expected=JSON.parse(fs.readFileSync(path.join(root,'data/network_profiles.json'))),d=JSON.parse(payload);
for(const r of expected){const got=vm.runInContext('profile(D.rows,'+r.cid+','+JSON.stringify(r.mode)+')',ctx);assert.deepEqual(JSON.parse(JSON.stringify(got)),r);}
const flatten=e=>[e.textContent,...(e.children||[]).map(flatten)].join(' ');
assert(ids.profile.textContent.includes('2 ensayos'));assert(ids.comparison.textContent.includes('2 rutas compartidas'));
assert(ids.routeChain.children.length>1);
ids.mode.value='unflagged';ids.mode.change();assert(ids.profile.textContent.includes('0 ensayos'));assert(ids.comparison.textContent.includes('no evaluable'));assert(flatten(ids.routeChain).includes('Sin ruta disponible'));
ids.mode.value='all';ids.compound.value='5281675';ids.compound.change();assert(ids.profile.textContent.includes('no hay ensayos recuperados'));assert(ids.paths.children.length===0);
ids.tradFilter.value='MTC';ids.tradFilter.input();assert.equal(ids.tradCards.children.length,2);
ids.tradFilter.value='no_match_x';ids.tradFilter.input();assert(flatten(ids.tradCards).includes('no evaluado'));
assert.equal(ids.formulaCards.children.length,5);assert.equal(ids.cases.children.length,8);
ids.graphSearch.value='R-HSA-140180';ids.graphSearch.input();assert(ids.graphResults.children.length>1);
ids.graphSearch.value='no_matchzz';ids.graphSearch.input();assert(flatten(ids.graphResults).includes('0 relaciones'));
console.log('Network UI PASS: 18 profiles match Python; compare, filter, absent route, traditions, formula and graph (DOM stub).');
