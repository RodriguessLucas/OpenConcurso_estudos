'use strict';
const bnbAreas=['Português','Raciocínio','TI • Desenvolvimento','Infra'];
const bnbModels={A:[15,15,40,1],B:[15,15,40,2],C:[10,10,40,2]};
const bnbWeeks=cycleWeeks
const bnbDiag='1.1 7.2 11.1 22.1 17.1 28.1 32.1 38.1 43.3 4.1 9.2 14.3 24.1 18.1 29.1 34.4 39.1 44.2 6.1 10.1 15.1 25.1 20.2 30.1 35.1 41.1 45.2'.split(' ').map(x=>'priv-fgv27-'+x.split('.').map(v=>v.padStart(2,'0')).join('-')+'-0');
let bnbPreset='B',bnbOpen=false;
function bnbLatest(){return [...(state.exams||[])].reverse().find(e=>e.result?.areas)}
function bnbArea(q){
 if(q.printVolume)return q.printVolume<=2?q.printVolume-1:q.printVolume<=8?2:3
 const volume=q.id?.match(/^priv-ciclo5-(\d{2})-\d{3}$/)
 if(volume){const v=Number(volume[1]);return v<=2?v-1:v<=8?2:3}
 const n=Number(q.topic.slice(1));return n<=6?0:n<=10?1:n<=42?2:3
}
function bnbSetup(){
 const m=bnbModels[bnbPreset];
 return `<details class="card" id="bnb-panel" ${bnbOpen?'open':''}><summary><strong>BNB TI 2027 · Cenários A, B e C</strong></summary>
 <p>Hipóteses de treino com questões autorais FGV de Desenvolvimento e gerais. Esta seleção é independente dos filtros do simulado livre.</p>
 <div class="row">${Object.entries(bnbModels).map(([k,[p,r,t,w]])=>`<button type="button" data-model="${k}" aria-pressed="${k===bnbPreset}" class="${k===bnbPreset?'primary':''}">${k} · ${p+r+t} questões · TI × ${w}</button>`).join('')}</div>
 <form id="bnb-form">${bnbAreas.slice(0,3).map((a,i)=>`<div class="row"><strong style="flex:1;min-width:145px">${a} · ${m[i]} itens</strong><label>Peso<input type="number" required min="0.1" max="10" step="0.1" name="w${i}" value="${i===2?m[3]:1}"></label><label>Meta mínima (%)<input type="number" name="min${i}" required min="0" max="100" value="50"></label></div>`).join('')}
 <div class="row"><label>Tempo (min)<input type="number" name="duration" min="1" max="600" required value="${2*(m[0]+m[1]+m[2])}"></label>
 <label>Padrão por bloco<select name="mix"><option value="60,30,10">Inicial · 60 / 30 / 10%</option><option value="30,45,25">Avançado · 30 / 45 / 25%</option><option value="100,0,0">Somente FGV</option><option value="0,100,0">Somente FGV+1</option><option value="0,0,100">Somente FGV+2</option></select></label>
 <label>Dificuldade dentro do padrão<select name="difficulty"><option value="">Todas</option><option>Fácil</option><option>Média</option><option>Difícil</option></select></label></div>
 <p class="muted">FGV / FGV+1 / FGV+2, com arredondamento por bloco. O padrão mede a complexidade do cenário. A dificuldade é estimada dentro de cada padrão. Prioriza questões ainda não respondidas e as apostilas revisadas. Pode incluir outros treinos do acervo. Erros e brancos valem zero.</p>
 <p id="bnb-total" aria-live="polite">${m[0]+m[1]+m[2]*m[3]} pontos</p><button class="primary">Iniciar cenário ${bnbPreset}</button> <button type="button" data-bnb-short>Treino curto · até 10 por bloco</button> <button type="button" data-cycle>Meu ciclo e diagnóstico</button></form></details>`
}
function bnbDraw(code,mix,difficulty=''){
 const seen=new Set(state.attempts.map(x=>x.question)),used=new Set(),ids=[];
 const pool=shuffleQuestionRows(state.questions.filter(q=>(!difficulty||q.difficulty===difficulty)&&(q.printVolume?q.printVolume<=8&&/^t\d+$/.test(q.topic)&&Number(q.topic.slice(1))<=42:/^priv-fgv27-\d\d-\d\d-[012]$/.test(q.id)||/^priv-ciclo4-0[1-8]-[123]$/.test(q.id)||/^priv-ciclo5-0[1-8]-\d{3}$/.test(q.id))&&!q.annulled&&!q.official&&q.options?.E))
 const rank=q=>2*Number(seen.has(q.id))+Number(!q.printVolume)
 pool.sort((a,b)=>rank(a)-rank(b))
 bnbModels[code].slice(0,3).forEach((n,i)=>{
  const count=mix.map(x=>Math.floor(n*x/100))
  const order=[0,1,2].sort((a,b)=>(n*mix[b])%100-(n*mix[a])%100)
  const missing=n-count.reduce((a,b)=>a+b,0)
  for(let j=0;j<missing;j++)count[order[j]]++
  count.forEach((amount,j)=>{
   const level=['FGV','FGV+1','FGV+2'][j]
   const matches=pool.filter(q=>bnbArea(q)===i&&q.trainingLevel===level&&!used.has(q.prompt.trim()))
   let taken=0
   for(const q of matches){
    if(taken===amount)break
    if(used.has(q.prompt.trim()))continue
    ids.push(q.id);used.add(q.prompt.trim());taken++
   }
   if(taken<amount)throw Error(`${bnbAreas[i]} · ${level} precisa de ${amount} itens, há ${taken}. Use Treino curto ou selecione Todas em dificuldade.`)
  })
 })
 return shuffleQuestionRows(ids)
}
function bnbDiagnosticReport(e){
 if(e?.bnb?.code!=='D')return ''
 const groups=['Português','Raciocínio','Programação','Arquitetura','Engenharia','Linguagens','Dados','Nuvem','Infra']
 return '<h3>Diagnóstico por matéria</h3>'+groups.map((g,i)=>{
  const hits=e.questions.filter((q,j)=>j%9===i&&e.answers[q.id]===q.answer)
  const safe=hits.filter(q=>!e.guessed.includes(q.id)).length
  return `<p>${g} · ${hits.length}/3 acertos · ${safe} seguros · ${safe<2?'Retomar teoria':safe===2?'Praticar':'Manter'}</p>`
 }).join('')
}
function bnbReport(e){
 if(!e?.result?.areas)return ''
 const r=e.result,rows=r.areas
 return `<section class="card"><span class="eyebrow">BNB • ${esc(e.title)}</span><h2>${r.weighted}% ponderado · ${r.accuracy}% bruto</h2>
 ${rows.map((a,i)=>`<p><strong>${bnbAreas[i]}</strong> · ${a.correct}/${a.total} acertos · ${a.safe} sem chute · peso ${e.bnb.weights[i]} · ${a.points} pts · perdeu ${a.lost} pts · ${a.met?'✓ atingiu':'abaixo de'} ${e.bnb.minimum[i]}%</p>`).join('')}
 ${rows.length===3?`<h3>Como ficariam os outros cenários?</h3><p>Projeção pelas taxas de acerto atuais, com pesos padrão.</p><div class="row">${Object.entries(bnbModels).map(([k,[p,l,t,w]])=>`<strong>${k} · ${(100*rows.reduce((sum,a,i)=>sum+a.correct/a.total*[p,l,t*w][i],0)/(p+l+t*w)).toFixed(1)}%</strong>`).join('')}</div>`:''}
 ${bnbDiagnosticReport(e)}<p>Metas pessoais por bloco. Cada erro convertido em acerto recupera o peso do bloco.</p><button data-cycle>Ver prioridades na trilha</button></section>`
}
function bnbPriorities(e){
 const gaps={}
 if(e)for(const q of e.questions){
  const ok=e.answers[q.id]===q.answer
  const last=state.attempts.filter(a=>a.question===q.id).at(-1)
  if(last?.correct&&!last.guessed&&last.exam!==e.id&&last.date>=new Date(e.finishedAt).toISOString().slice(0,10))continue
  if(!ok||e.guessed.includes(q.id))gaps[q.topic]=(gaps[q.topic]||0)+e.bnb.weights[bnbArea(q)]*(ok?.5:1)
 }
 return Object.keys(gaps).sort((a,b)=>gaps[b]-gaps[a])
}
function bnbName(id){return state.topics.find(t=>t.id===id)?.title||id}
function bnbPlan(){return /bnb|banco do nordeste/i.test(wsActive()?.name||'')}
function bnbCycle(weeksOnly=false){

 const recent=bnbLatest(),priority=bnbPriorities(recent),done=JSON.parse(localStorage.getItem('bnbWeeks')||'{}')
 if(recent?.bnb?.code==='D'){
  priority.sort((a,b)=>bnbWeeks.flat().indexOf(Number(a.slice(1)))-bnbWeeks.flat().indexOf(Number(b.slice(1))))
 }
 const volumes=library.filter(m=>m.title?.startsWith('BNB • Apostila ')).sort((a,b)=>Number(b.title.match(/Edição (\d+)$/)?.[1]||4)-Number(a.title.match(/Edição (\d+)$/)?.[1]||4)||a.title.localeCompare(b.title))
 const topicName=n=>library.find(x=>x.title?.startsWith('FGV 2027 · V3 · '+String(n).padStart(2,'0')+' - '))?.title.split(' · ')[2].slice(5)||bnbName('t'+n)
 const book=code=>{
  const [v,ch]=code.split('.').map(Number)
  const f=volumes.find(m=>m.title.startsWith('BNB • Apostila '+String(v).padStart(2,'0')+' - '))
  return f?`<a class="cycle-link" target="_blank" rel="noopener" href="/${esc(f.path)}#page=${ch+2}">${esc(f.title.split(' - ').slice(1).join(' - '))} · cap. ${code} · p. ${ch+2}</a>`:'Cap. '+code
 }
 const total=bnbWeeks.flat().filter(n=>done[n]).length
 const current=bnbWeeks.findIndex(w=>w.some(n=>!done[n]))
 const adaptive=bnbPracticeIndex(state)
 if(adaptive.byId.size&&!localStorage.getItem('bnbMonday4'))localStorage.setItem('bnbMonday4',cycleStart())
 const line=n=>{
  const pending=state.reviews.filter(r=>r.topic==='t'+n&&!r.done).sort((a,b)=>a.due.localeCompare(b.due))
  const dates=pending.map(r=>r.due.split('-').reverse().slice(0,2).join('/')).join(' · ')

  const prefix='FGV 2027 · V3 · '+String(n).padStart(2,'0')+' - '
  const files=library.filter(x=>x.title?.startsWith(prefix)).sort((a,b)=>a.title.localeCompare(b.title))
  return `<div class="bnb-topic"><label><input type="checkbox" style="width:auto" data-done="${n}" ${done[n]?'checked':''}> ${esc(files[0]?.title.split(' · ')[2]||bnbName('t'+n))}</label><div class="row">${files.map((f,i)=>`<a target="_blank" rel="noopener" href="/${esc(f.path)}">${['Guia','Exercícios','Mapa'][i]}</a>`).join('')}${adaptive.topics.get(n)?.rows.length?'':`<button data-practice-bnb="t${n}">Praticar</button>`}</div>
  ${bnbPracticeButton(adaptive.topics.get(n))}
  ${dates?`<button data-bnb-reviews>Revisões · ${esc(dates)}</button>`:''}</div>`
 }
 const intro=weeksOnly?"":`<section class="card"><span class="eyebrow">BNB TI 2027 · DESENVOLVIMENTO + INFRA</span><h2>Meu ciclo BNB</h2>
 <p>9 semanas · segunda a sexta com carga ajustável, sábado de treino e domingo livre.</p>
 <button class="primary" data-diag>Diagnóstico · 27 questões em 54 min</button>
 <details><summary>Já fiz o teste no HTML</summary><p>Use Exportar para OpenConcursos no arquivo original e selecione o JSON aqui. As 27 respostas serão registradas no histórico.</p><input type="file" accept=".json" id="bnb-import"></details>
 ${bnbDiagnosticReport([...(state.exams||[])].reverse().find(e=>e.result&&e.bnb?.code==="D"))}<h3>Próximas sessões</h3>${priority.length?'<p>Lacunas do último treino BNB · no diagnóstico, comece pela ordem do ciclo. Nos simulados, priorize a maior perda ponderada.</p>'+priority.slice(0,2).map(t=>line(Number(t.slice(1)))).join(''):'Comece pela primeira semana ou faça o diagnóstico.'}

 <p class="muted">Marque um tópico para agendar revisões em 1, 7 e 21 dias. Desmarcar mantém as revisões. O progresso semanal fica neste navegador e as revisões ficam no sistema.</p></section>
`
 return `${intro}<section class="card"><div class="row spread"><h2>Meu ciclo BNB</h2><strong>${total} de 47 tópicos estudados</strong></div>
 <progress style="width:100%;accent-color:#168772" max="47" value="${total}"></progress>
 <p>Ao marcar como estudado ou responder no treino do dia, você agenda revisões em 1, 7 e 21 dias. Desmarcar preserva sua agenda.</p>
 ${adaptive.byId.size?bnbPracticePanel(adaptive):''}
 <button data-bnb-reviews>Revisões de hoje e atrasadas · ${due().filter(r=>/^t([1-9]|[1-3]\d|4[0-7])$/.test(r.topic)).length}</button></section>
 ${volumes.length?`<details class="card"><summary>Para imprimir · plano e apostilas por matéria</summary>${volumes.map(f=>`<p><a target="_blank" rel="noopener" href="/${esc(f.path)}">${esc(f.title.replace('BNB • Apostila ',''))}</a> · ${f.pages} pág.</p>`).join('')}</details>`:''}
 ${cycleSchedule({line,book,done,practice:adaptive.byId.size?bnbCalendarAction:null,topicName:n=>esc(topicName(n)),start:cycleStart()})}`
}
function bnbChat(message){
 const s=norm(message),match=s.match(/\b(?:cenario|modelo)\s*([abc])\b/)
 if(match&&/simulad|bnb|trein|mont|prepar|criar/.test(s)){
  const code=match[1].toUpperCase(),[p,r,t,w]=bnbModels[code]
  return {response:`Cenário ${code} preparado para conferir. Português ${p}, Raciocínio ${r}, TI ${t} com peso ${w}. Ajuste as metas antes de iniciar.`,actions:[{type:'navigate',destination:'exams',bnbCode:code,label:'Configurar cenário '+code}]}
 }
 if(/meu ciclo|diagnostico bnb|trilha bnb/.test(s))return {response:'A trilha de nove semanas e o teste estão disponíveis.',actions:[{type:'navigate',destination:'trail',bnbCycle:true,label:'Meu ciclo BNB'}]}
 if(/nota ponderada|meu ultimo simulado bnb|priorizar.*bnb|comparar cenarios/.test(s)){
  const e=bnbLatest(),topics=bnbPriorities(e).slice(0,2).map(bnbName)
  return {response:e?`${e.title} • ${e.result.points}/${e.result.maxPoints} pontos (${e.result.weighted}%). ${topics.length?'Priorize '+topics.join(' e '):'Sem lacunas registradas.'}`:'Faça primeiro um diagnóstico ou cenário BNB.',actions:[{type:'navigate',destination:'trail',bnbCycle:true,label:'Abrir prioridades'}]}
 }
}
async function bnbStart(body){
 if(await examRequest({action:'start',scoreMode:'simple',...body})){bnbOpen=false;trailData=null;navigate('exams')}
}
function bnbDiagnostic(data){
 const body={ids:bnbDiag,minutes:54,title:'Diagnóstico BNB • 27 itens',bnb:{code:'D',weights:[1,1,1,1],minimum:[60,60,60,60]}}
 if(data){
  if(data.version!=='bnb-ciclo-01'||!bnbDiag.every((id,i)=>['A','B','C','D','E'].includes(data.a?.[i]?.k)))throw Error('Exporte o teste completo do Meu ciclo BNB.')
  body.importAnswers=Object.fromEntries(bnbDiag.map((id,i)=>[id,data.a[i].k]))
  body.importGuessed=bnbDiag.filter((id,i)=>data.a[i].d)
 }
 return body
}
document.addEventListener('click',ev=>{
 const b=ev.target.closest('button')
 if(!b)return
 if(b.hasAttribute('data-bnb-short')){
  const f=new FormData(b.form),mix=f.get('mix').split(',').map(Number),difficulty=f.get('difficulty')
  const matches=shuffleQuestionRows(state.questions.filter(q=>q.printVolume&&q.printVolume<=8&&!q.annulled&&(!difficulty||q.difficulty===difficulty)&&mix[['FGV','FGV+1','FGV+2'].indexOf(q.trainingLevel)]>0))
  const ids=[0,1,2].flatMap(i=>matches.filter(q=>bnbArea(q)===i).slice(0,10).map(q=>q.id))
  if(!ids.length){$('#bnb-total').textContent='Nenhum item disponível para este treino.';return}
  bankFilters={ids,annulled:'no',selectionLabel:'Treino curto · '+ids.length+' questões das apostilas · sem pesos ou proporções fixas'}
  bankPage=0;navigate('questions');return
 }
 if(b.dataset.bnbBenchmark){
  const part=Number(b.dataset.bnbBenchmark)
  const ids=bnbOfficialSets(state.questions)[part-1]
  if(ids?.length===24&&confirm('Iniciar agora o bloco oficial '+part+'? São 24 questões em 54 minutos.'))bnbStart({ids,title:'FGV · DATAPREV 2024 · Bloco '+part,minutes:54})
  return
 }
 if(b.matches('[data-cycle-set],[data-cycle-week],[data-cycle-due],[data-cycle-review],[data-cycle-all]'))return bnbOpenPractice(b)
 if(b.hasAttribute('data-bnb-reviews'))navigate('reviews')
 if(b.dataset.model){bnbPreset=b.dataset.model;bnbOpen=true;$('#bnb-panel').outerHTML=bnbSetup()}
 if(b.hasAttribute('data-cycle')){trailPanel='cycle';navigate('trail')}
 if(b.hasAttribute('data-diag'))bnbStart(bnbDiagnostic())
 if(b.dataset.practiceBnb){
  const ids=state.questions.filter(q=>q.topic===b.dataset.practiceBnb&&!q.annulled).map(q=>q.id)
  if(!ids.length)return alert('Sem questões disponíveis para este tema.')
  bankFilters={ids,annulled:'no',selectionLabel:bnbName(b.dataset.practiceBnb)};bankPage=0;navigate('questions')
 }
})
document.addEventListener('input',ev=>{
 if(ev.target.form?.id!=='bnb-form')return
 const f=new FormData(ev.target.form)
 $('#bnb-total').textContent=Number(bnbModels[bnbPreset].slice(0,3).reduce((p,n,i)=>p+n*Number(f.get('w'+i)),0).toFixed(2))+' pontos'
})
document.addEventListener('change',async ev=>{
 const input=ev.target
 if(input.id==='cycle-start'||input.id==='cycle-hours'){
  if(!input.value||!input.checkValidity()){input.reportValidity();return}
  localStorage.setItem(input.id==='cycle-start'?'bnbMonday4':'bnbHours4',input.value)
  render();return
 }
 if(input.dataset.done){
  const done=JSON.parse(localStorage.getItem('bnbWeeks')||'{}')
  const n=input.dataset.done,checked=input.checked,topic='t'+n
  if(busy){input.checked=!checked;return}
  const old=localStorage.getItem('bnbWeeks')
  const opened=[...document.querySelectorAll('.bnb-week')].map(d=>d.open)
  done[n]=checked
  try{
   localStorage.setItem('bnbWeeks',JSON.stringify(done))
   if(checked)await change(()=>{
    bnbPlanReviews(topic)
   })
   else render()
   document.querySelectorAll('.bnb-week').forEach((d,i)=>d.open=opened[i])
  }catch(err){
   if(old===null)localStorage.removeItem('bnbWeeks')
   else localStorage.setItem('bnbWeeks',old)
   input.checked=!checked
   alert(err.message)
  }
 }
 if(input.id==='bnb-import'&&input.files[0])try{
  const data=JSON.parse(await input.files[0].text()),body=bnbDiagnostic(data)
  if(confirm('Registrar as 27 respostas e os chutes no histórico?')){
   await bnbStart(body)
   if(tab==='exams'&&data.done)localStorage.setItem('bnbWeeks',JSON.stringify({...JSON.parse(localStorage.getItem('bnbWeeks')||'{}'),...Object.fromEntries(Object.entries(data.done).filter(([k,v])=>Number(k)>=1&&Number(k)<=47&&v===true))}))
  }
 }catch(e){alert(e.message)}
})
document.addEventListener('submit',ev=>{
 if(ev.target.id!=='bnb-form')return
 ev.preventDefault()
 const f=new FormData(ev.target),values=k=>[0,1,2].map(i=>Number(f.get(k+i)))
 try{
  const ids=bnbDraw(bnbPreset,f.get('mix').split(',').map(Number),f.get('difficulty'))
  bnbStart({ids,title:'BNB TI 2027 · Cenário '+bnbPreset,minutes:Number(f.get('duration')),bnb:{code:bnbPreset,weights:values('w'),minimum:values('min')}})
 }catch(e){$('#bnb-total').textContent=e.message}
})


// Os três lotes anteriores ao ciclo usavam apenas o volume como assunto.
// Cada linha segue a ordem das dez questões publicadas naquele volume.
const bnbLegacyTopics=[
 [4,1,4,5,1,4,4,4,6,1], [9,9,7,10,9,9,9,7,10,10],
 [15,14,11,15,15,14,15,14,11,14], [23,22,23,23,13,24,24,13,24,22],
 [18,17,18,20,20,20,17,21,20,20], [30,30,29,29,28,30,29,24,29,28],
 [34,34,34,37,34,33,34,34,35,37], [38,38,38,38,38,38,38,41,24,38],
 43,[41,46,46,46,41,46,42,46,46,46],44,45,43,
 [35,35,35,35,35,35,35,34,35,35],[44,44,39,30,44,39,30,44,30,39],
 47,[27,27,27,39,27,27,27,27,27,27],25,26
]
function bnbPracticeTopic(q){
 const direct=/^t(\d+)$/.exec(q.topic)
 if(direct)return Number(direct[1])
 if(!q.topic?.startsWith('bnbauthor-v'))return null
 const row=bnbLegacyTopics[q.printVolume-1]
 if(typeof row==='number')return row
 if(q.id.startsWith('bnb-pre27-FGV-'))return row[0]
 const num=Number(q.id.split('-').at(-1))
 if(q.id.startsWith('bnbr2-fgv-'))return row[1+(num-1)%3]
 if(q.id.startsWith('bnbr3-fgv-'))return row[3+num]
 if(q.printVolume===6)return 31
 return null
}
const bnbScales=['FGV','FGV+1','FGV+2'],bnbGrades=['Fácil','Média','Difícil']
const bnbStep=q=>3*bnbScales.indexOf(q.trainingLevel)+bnbGrades.indexOf(q.difficulty)
const bnbSafe=a=>a.correct&&!a.guessed&&a.confidence!=='low'
const bnbStepName=n=>bnbScales[Math.floor(n/3)]+' · '+bnbGrades[n%3]
function bnbPracticeIndex(data){
 const topics=new Map(cycleWeeks.flat().map(n=>[n,{n,rows:[],latest:new Map(),block:new Map(),step:0}]))
 const byId=new Map()
 for(const q of data.questions){
  if(q.printSeries!=='BNB TI · Edição 7'||q.official||q.annulled||q.board!=='FGV')continue
  const t=topics.get(bnbPracticeTopic(q))
  if(!t)continue
  t.rows.push(q);byId.set(q.id,t)
 }
 // Apenas uma resposta por item no bloco. A ordem do histórico é a ordem de envio.
 for(const a of data.attempts){
  const t=byId.get(a.question)
  if(!t)continue
  t.latest.set(a.question,a)
  t.block.set(a.question,a)
  const size=Math.min(5,t.rows.length)
  if(t.block.size<size)continue
  const score=[...t.block.values()].filter(bnbSafe).length/size
  t.step=Math.max(0,Math.min(8,t.step+(score>=.8?1:score<.6?-1:0)))
  t.lastScore=Math.round(100*score)
  t.block.clear()
 }
 return {topics,byId}
}
function bnbPick(index,ns,limit,mode,offset=0){
 if(mode==='week')ns=ns.slice().sort((a,b)=>{
  const gap=n=>[...index.topics.get(n).latest.values()].filter(x=>!bnbSafe(x)).length
  return gap(b)-gap(a)
 })
 const groups=ns.map(n=>{
  const t=index.topics.get(n)
  const rank=q=>{
   const a=t.latest.get(q.id),weak=a&&!bnbSafe(a)
   const delta=bnbStep(q)-t.step
   // A revisão curta recupera erros. Em 21 dias, testar transferência com inéditas.
   const retry=mode==='week'||(mode==='review'&&offset!==21)
   const priority=retry?(weak?0:!a?1:2):(!a?0:weak?1:2)
   return [Number(t.block.has(q.id)&&!retry&&mode!=='review'),priority,Math.abs(delta),Number(delta>0),a?.date||'']
  }
  return shuffleQuestionRows(t.rows.slice()).map(q=>({q,r:rank(q)})).sort((a,b)=>{
   for(let i=0;i<a.r.length;i++)if(a.r[i]!==b.r[i])return a.r[i]<b.r[i]?-1:1
   return 0
  }).map(x=>x.q.id)
 })
 const result=[]
 while(result.length<limit&&groups.some(g=>g.length)){
  for(const group of groups)if(group.length&&result.length<limit)result.push(group.shift())
 }
 return result
}
function bnbPlanReviews(topic){
 for(const gap of [1,7,21]){
  const date=after(gap)
  const existing=state.reviews.find(r=>r.topic===topic&&r.due===date&&(!r.done||r.bnbCycle))
  if(existing&&!existing.done&&!existing.trailPlan){existing.bnbCycle=true;existing.bnbOffset??=gap}
  if(!existing)
   state.reviews.push({id:id(),topic,due:date,done:false,bnbCycle:true,bnbOffset:gap})
 }
}
function bnbOfficialSets(questions){
 // Intercala por matéria. Os blocos ficam estáveis mesmo depois de responder.
 const eligible=questions.filter(q=>q.official&&!q.annulled&&q.board==='FGV'&&q.id.startsWith('dataprev24-fgv-dev-t1-'))
 eligible.sort((a,b)=>a.topic.localeCompare(b.topic)||a.id.localeCompare(b.id,'pt-BR',{numeric:true}))
 return [0,1].map(parity=>eligible.filter((_,i)=>i%2===parity).slice(0,24).map(q=>q.id))
}
function bnbBenchmarkPanel(){
 const blocks=bnbOfficialSets(state.questions)
 if(blocks.some(ids=>ids.length<24))return ''
 return `<details><summary>Medir evolução · 2 blocos oficiais FGV</summary>
 <p>DATAPREV 2024 · Desenvolvimento. Faça o primeiro agora e reserve o segundo para daqui a 14 dias. São 54 minutos por bloco, sem consulta. Os itens são oficiais, a divisão e o tempo são de treino. Os resultados ficam em Simulados e não alteram o nível das autorais.</p>
 <div class="row">${blocks.map((ids,i)=>{
  const attempts=ids.map(k=>state.attempts.find(a=>a.question===k)).filter(Boolean)
  return `<div><button data-bnb-benchmark="${i+1}">Bloco ${i+1} · 24 questões</button><small>${attempts.length?attempts.length+' já vistas · '+attempts.filter(bnbSafe).length+' seguras na primeira tentativa':'Todas inéditas para você'}</small></div>`
 }).join('')}</div></details>`
}
function bnbPracticePanel(index){
 const seen=[...index.topics.values()].reduce((a,t)=>a+t.latest.size,0)
 const pending=due().filter(r=>r.bnbCycle&&index.topics.get(Number(r.topic.slice(1)))?.rows.length).sort((a,b)=>a.due.localeCompare(b.due))
 const tasks=pending.map(r=>`<div class="row spread"><span>${esc(bnbName(r.topic))} · ${esc(r.due.split('-').reverse().join('/'))}</span><button data-cycle-due="${esc(r.id)}">Revisar 2 questões</button></div>`)
 const today=cycleDays.flatMap((week,w)=>week.map((lesson,d)=>({ns:[].concat(lesson[0]),i:w*7+d}))).find(x=>{
  const date=new Date(cycleStart()+'T12:00:00');date.setDate(date.getDate()+x.i);return day(date)===day()
 })
 return `<div class="cycle-practice"><h3>Treino adaptativo · edição 7</h3>
 <p><strong>${seen} de ${index.byId.size} questões</strong> já respondidas · ${pending.length} revisões do ciclo para hoje ou em atraso</p>
 ${today?`<button class="primary" data-cycle-set="${today.ns.join(',')}">Treinar hoje · ${today.ns.map(n=>esc(bnbName('t'+n))).join(' e ')}</button>`:''}
 ${tasks.slice(0,3).join('')}${tasks.length>3?`<details><summary>Mais ${tasks.length-3} revisões</summary>${tasks.slice(3).join('')}</details>`:''}
 ${bnbBenchmarkPanel()}<details><summary>Como o nível muda</summary><p>Você começa em FGV fácil por tópico. Em blocos de 5 questões diferentes, 80% de acertos seguros avançam um passo e menos de 60% recuam um. Em temas menores, vale o total disponível. Chute ou confiança baixa não conta como acerto seguro.</p><p>Fácil → média → difícil em FGV, depois FGV+1 e FGV+2. A meta orienta o próximo lote. Usamos níveis próximos quando faltam inéditas. Revisões de 1 e 7 dias priorizam erros e dúvidas. Em 21 dias, priorizam inéditas.</p></details></div>`
}
function bnbPracticeButton(t){
 if(!t?.rows.length)return ''
 const safe=[...t.latest.values()].filter(bnbSafe).length
 return `<div class="cycle-practice"><strong>Meta · ${bnbStepName(t.step)}</strong> · ${t.latest.size}/${t.rows.length} vistas · ${safe} seguras
 <small>Bloco atual · ${t.block.size}/${Math.min(5,t.rows.length)}${t.lastScore==null?'':' · anterior '+t.lastScore+'% seguros'}</small>
 <div class="row"><button class="primary" data-cycle-set="${t.n}">Treinar ${Math.min(t.rows.length,bnbDailySize())} questões</button><button data-cycle-all="${t.n}">Ver todas (${t.rows.length})</button></div></div>`
}
function bnbDailySize(){
 return ({1:5,2:10,4:15,6:20})[localStorage.getItem('bnbHours4')]||5
}
function bnbOpenPractice(b){
 const index=bnbPracticeIndex(state)
 const r=b.dataset.cycleDue?due().find(r=>r.id===b.dataset.cycleDue&&r.bnbCycle):null
 if(b.dataset.cycleDue&&!r){render();return}
 const mode=r||b.dataset.cycleReview?'review':b.dataset.cycleWeek?'week':b.dataset.cycleAll?'all':'lesson'
 const ns=r?[Number(r.topic.slice(1))]:(b.dataset.cycleSet||b.dataset.cycleReview||b.dataset.cycleWeek||b.dataset.cycleAll).split(',').map(Number)
 const limit=mode==='week'?20:mode==='review'?2*ns.length:mode==='all'?Infinity:bnbDailySize()
 const ids=bnbPick(index,ns,limit,mode,r?.bnbOffset||Number(b.dataset.gap))
 if(!ids.length)return
 const title=mode==='week'?'Treino semanal':mode==='review'?'Revisão':mode==='all'?'Acervo do tópico':'Treino do dia'
 const label=title+' · '+(mode==='week'?'20 questões no máximo':ns.map(n=>bnbName('t'+n)).join(' e '))
 bankFilters={ids,annulled:'no',selectionLabel:label,cycleBatch:{id:id(),mode,review:r?.id,ns}}
 bankPage=0
 if(typeof trailPractice!=='undefined')trailPractice=null
 if(mode!=='all'){ids.forEach(k=>clearBankQuestion(k,false));persistBankClears()}
 navigate('questions')
}
function bnbBatchAnswer(q,a){
 const batch=bankFilters.cycleBatch
 if(!batch||!bankFilters.ids?.includes(q.id)||batch.mode==='all')return false
 const n=bnbPracticeTopic(q),topic='t'+n
 a.bnbBatch=batch.id
 const review=state.reviews.find(r=>r.id===batch.review&&r.bnbCycle&&!r.done&&r.due<=day())
 const sent=new Set(state.attempts.filter(x=>x.bnbBatch===batch.id).map(x=>x.question))
 if(review&&sent.size===bankFilters.ids.length){
  review.done=true;review.completed=day();review.rating='Treino de revisão'
 }
 if(!bnbSafe(a)||batch.mode==='lesson'&&!state.attempts.some(x=>x!==a&&x.bnbBatch&&x.date===a.date&&x.bnbStudy===n)){
  bnbPlanReviews(topic)
  if(batch.mode==='lesson')a.bnbStudy=n
 }
 return true
}
function bnbBatchInfo(){
 const batch=bankFilters.cycleBatch
 if(!batch||!bankFilters.ids?.length)return ''
 const answers=new Map(state.attempts.filter(a=>a.bnbBatch===batch.id).map(a=>[a.question,a]))
 return `<div class="row spread cycle-practice"><strong>${batch.mode==='all'?'Coleção do tópico':answers.size+' / '+bankFilters.ids.length+' respondidas · '+[...answers.values()].filter(bnbSafe).length+' seguras'}${batch.review&&answers.size===bankFilters.ids.length?' · Revisão concluída':''}</strong><button data-cycle>Voltar ao Meu Ciclo BNB</button></div>`
}


function bnbCalendarAction(ns,gap){
 if(!gap)return `<button data-cycle-week="${ns.join(',')}">Treinar a semana · até 20 questões</button>`
 const scheduled=state.reviews.filter(r=>r.bnbCycle&&ns.includes(Number(r.topic.slice(1)))&&r.bnbOffset===gap)
 const ready=scheduled.filter(r=>!r.done&&r.due<=day())
 if(ready.length)return ready.map(r=>`<button data-cycle-due="${esc(r.id)}">Revisar · ${esc(bnbName(r.topic))}</button>`).join(' ')
 const status=scheduled.length?(scheduled.every(r=>r.done)?'✓ Revisada':('Na agenda · '+scheduled.filter(r=>!r.done).map(r=>r.due.slice(5).split('-').reverse().join('/')).join(', '))):'Prevista'
 return `<small>${status}</small> <button data-cycle-review="${ns.join(',')}" data-gap="${gap}">Praticar ${ns.length*2}</button>`
}

function bnbOpenLink(hash){
 const match=/^#bnb\/(lesson|week|review)\/(\d{1,2}(?:,\d{1,2})?)(?:\/(1|7|21))?$/.exec(hash)
 if(!match)return
 const [,mode,key,gap]=match,ns=key.split(',').map(Number)
 if(mode==='week'?ns.length!==1||ns[0]<1||ns[0]>9:ns.some(n=>!cycleWeeks.flat().includes(n)))return
 if(!state.questions.some(q=>q.printSeries==='BNB TI · Edição 7'))return
 trailPanel='cycle'
 const dataset={}
 if(mode==='week')dataset.cycleWeek=(ns[0]===9?cycleWeeks.flat():cycleWeeks[ns[0]-1]).join(',')
 else if(mode==='lesson')dataset.cycleSet=key
 else {
  const ready=due().find(r=>r.bnbCycle&&r.topic==='t'+ns[0]&&r.bnbOffset===Number(gap))
  if(ready&&ns.length===1)dataset.cycleDue=ready.id
  else {dataset.cycleReview=key;dataset.gap=gap}
 }
 bnbOpenPractice({dataset})
}
