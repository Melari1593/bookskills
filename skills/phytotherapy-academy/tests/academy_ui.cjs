const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const root=path.join(__dirname,'..'),h=fs.readFileSync(path.join(root,'academy.html'),'utf8'),payload=h.match(/<script type="application\/json" id="payload">(.*?)<\/script>/s)[1],code=h.match(/<script>\s*([\s\S]*?)<\/script>/)[1],ids={};
function elem(tag){let v='';return {tag,style:{},checked:false,scrollIntoView(){},children:[],textContent:'',className:'',set id(i){ids[i]=this},get value(){return v},set value(x){v=String(x)},append(...x){this.children.push(...x);if(tag==='select'&&!v&&x[0]?.tag==='option')v=x[0].value},replaceChildren(...x){this.children=[];this.textContent='';this.append(...x)},addEventListener(k,f){this[k]=f},setAttribute(k,v){this[k]=v},querySelectorAll(sel){let walk=e=>[e,...(e.children||[]).flatMap(walk)];return this.children.flatMap(walk).filter(x=>x.tag==='input'&&(sel==='input'||x.checked))}}}
for(const m of h.matchAll(/<([a-z]+)[^>]*\sid="([^"]+)"[^>]*>/g)){ids[m[2]]=elem(m[1]);const v=m[0].match(/value="([^"]+)"/);if(v)ids[m[2]].value=v[1]}
ids.payload.textContent=payload;
const saved=new Map();const ctx={localStorage:{getItem:k=>saved.get(k)||null,setItem:(k,v)=>saved.set(k,v)},document:{getElementById:i=>ids[i],createElement:elem,createTextNode:t=>({textContent:t})}};
vm.createContext(ctx);vm.runInContext(code,ctx);



const fixtures=JSON.parse(fs.readFileSync(path.join(root,'tests/academy_fixtures.json')));
for(const f of fixtures){const got=vm.runInContext('status(A,'+JSON.stringify(f.state)+','+JSON.stringify(f.day)+')',ctx);assert.deepEqual(JSON.parse(JSON.stringify(got)),f.expected)}
const flatten=e=>[e.textContent,...(e.children||[]).map(flatten)].join(' ');
assert(flatten(ids.stats).includes('0/24'));assert(flatten(ids.nextStep).includes('W01'));
ids.practiceScore.value=90;ids.practiceSafety.checked=true;ids.savePractice.click();assert(flatten(ids.stats).includes('1/24'));
ids.week.value='W02';ids.week.change();ids.practiceScore.value=90;ids.practiceSafety.checked=true;ids.savePractice.click();assert(flatten(ids.nextStep).includes('M01'));
ids.submitQuiz.click();assert(flatten(ids.feedback).includes('No evaluado'));
const d=JSON.parse(payload).data, qs=d.questions.filter(q=>q.module==='M01');
for(let i=0;i<qs.length;i++){const q=qs[i],choice=q.critical?(q.correct+1)%4:q.correct;const inp=ids.questions.children[i].children.filter(c=>c.tag==='label')[choice].children[0];inp.change()}
ids.submitQuiz.click();assert(flatten(ids.feedback).includes('Criterios críticos no superados'));assert(flatten(ids.nextStep).includes('preguntas incorrectas'));
ids.quizModule.change();for(let i=0;i<qs.length;i++){let q=qs[i];ids.questions.children[i].children.filter(c=>c.tag==='label')[q.correct].children[0].change()}
ids.submitQuiz.click();assert(flatten(ids.stats).includes('1/12'));assert(flatten(ids.nextStep).includes('W03'));
ids.exportState.click();let exported=JSON.parse(ids.backupText.value);assert.equal(exported.quizzes.M01.attempts,2);assert.equal(JSON.parse(saved.get('phytotherapy-academy-v1.0')).quizzes.M01.attempts,2);
ids.backupText.value='{}';ids.confirmImport.checked=true;ids.importState.click();assert(ids.backupStatus.textContent.includes('No importado'));assert(flatten(ids.stats).includes('1/12'));
ids.backupText.value=JSON.stringify(fixtures[4].state);ids.confirmImport.checked=false;ids.importState.click();assert(flatten(ids.stats).includes('1/12'));
ids.confirmImport.checked=true;ids.importState.click();assert(flatten(ids.stats).includes('12/12'));assert(flatten(ids.grades).includes('Dominio autoevaluado completo'));
ids.confirmReset.checked=false;ids.resetState.click();assert(flatten(ids.stats).includes('12/12'));ids.confirmReset.checked=true;ids.resetState.click();assert(flatten(ids.stats).includes('0/24'));
ids.graphSearch.value='ACA-M03';ids.graphSearch.input();assert(ids.graphResults.children.length>1);
ids.resourceFilter.value='no_matchzz';ids.resourceFilter.input();assert(flatten(ids.resourceList).includes('Sin fuente'));
console.log('Academy UI PASS: six Python/JS state fixtures, grading and critical gate, remediation/next week, export, validated confirmed import, reset and graph (DOM stub).');
