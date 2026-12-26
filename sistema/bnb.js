'use strict';
const bnbAreas=['Português','Raciocínio','TI • Desenvolvimento','Infra'];
const bnbModels={A:[15,15,40,1],B:[15,15,40,2],C:[10,10,40,2]};
const bnbWeeks=[[1,7,11,14,43],[2,8,12,13,15,44],[3,9,16,17,18,45],[4,10,19,20,21,46],[5,22,23,24,25,47],[6,26,27,28,29],[30,31,32,33,34],[35,36,37,38],[39,40,41,42]];
const bnbDiag='1.1 7.2 11.1 22.1 17.1 28.1 32.1 38.1 43.3 4.1 9.2 14.3 24.1 18.1 29.1 34.4 39.1 44.2 6.1 10.1 15.1 25.1 20.2 30.1 35.1 41.1 45.2'.split(' ').map(x=>'priv-fgv27-'+x.split('.').map(v=>v.padStart(2,'0')).join('-')+'-0');
let bnbPreset='B',bnbOpen=false;
function bnbLatest(){return [...(state.exams||[])].reverse().find(e=>e.result?.areas)}
function bnbArea(q){const n=Number(q.topic.slice(1));return n<=6?0:n<=10?1:n<=42?2:3}
function bnbSetup(){
 const m=bnbModels[bnbPreset];
 return `<details class="card" id="bnb-panel" ${bnbOpen?'open':''}><summary><strong>BNB TI 2027 · Cenários A, B e C</strong></summary>
 <p>Hipóteses de treino com questões autorais FGV de Desenvolvimento e gerais. Esta seleção é independente dos filtros do simulado livre.</p>
 <div class="row">${Object.entries(bnbModels).map(([k,[p,r,t,w]])=>`<button type="button" data-model="${k}" aria-pressed="${k===bnbPreset}" class="${k===bnbPreset?'primary':''}">${k} · ${p+r+t} questões · TI × ${w}</button>`).join('')}</div>
 <form id="bnb-form">${bnbAreas.slice(0,3).map((a,i)=>`<div class="row"><strong style="flex:1;min-width:145px">${a} · ${m[i]} itens</strong><label>Peso<input type="number" required min="0.1" max="10" step="0.1" name="w${i}" value="${i===2?m[3]:1}"></label><label>Meta mínima (%)<input type="number" name="min${i}" required min="0" max="100" value="50"></label></div>`).join('')}
 <div class="row"><label>Tempo (min)<input type="number" name="duration" min="1" max="600" required value="${2*(m[0]+m[1]+m[2])}"></label>
 <label>Dificuldade por bloco<select name="mix"><option value="60,30,10">Inicial · 60 / 30 / 10%</option><option value="30,45,25">Avançado · 30 / 45 / 25%</option><option value="100,0,0">Somente FGV</option></select></label></div>
 <p class="muted">FGV / FGV+1 / FGV+2, com arredondamento por bloco. Prioriza inéditas e depois edições revisadas. Inclui itens provisórios. Erros e brancos valem zero.</p>
 <p id="bnb-total" aria-live="polite">${m[0]+m[1]+m[2]*m[3]} pontos</p><button class="primary">Iniciar cenário ${bnbPreset}</button> <button type="button" data-cycle>Meu ciclo e diagnóstico</button></form></details>`
}
function bnbDraw(code,mix){
 const seen=new Set(state.attempts.map(x=>x.question)),used=new Set(),ids=[];
 const pool=shuffleQuestionRows(state.questions.filter(q=>/^priv-fgv27-\d\d-\d\d-[012]$/.test(q.id)&&!q.annulled&&!q.official&&q.options?.E))
 const rank=q=>2*Number(seen.has(q.id))+Number(!q.edition)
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
   if(taken<amount)throw Error(`${bnbAreas[i]} · ${level} precisa de ${amount} itens, há ${taken}. Escolha outra distribuição ou complete a coleção particular.`)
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
function bnbCycle(){
 const recent=bnbLatest(),priority=bnbPriorities(recent),done=JSON.parse(localStorage.getItem('bnbWeeks')||'{}')
 const line=n=>{
  const prefix='FGV 2027 · V3 · '+String(n).padStart(2,'0')+' - '
  const files=library.filter(x=>x.title?.startsWith(prefix)).sort((a,b)=>a.title.localeCompare(b.title))
  return `<div style="padding:10px 0"><label><input type="checkbox" style="width:auto" data-done="${n}" ${done[n]?'checked':''}> ${esc(files[0]?.title.split(' · ')[2]||bnbName('t'+n))}</label><div class="row">${files.map((f,i)=>`<a target="_blank" rel="noopener" href="/${esc(f.path)}">${['Guia','Exercícios','Mapa'][i]}</a>`).join('')}<button data-practice-bnb="t${n}">Praticar</button></div></div>`
 }
 return `<section class="card"><span class="eyebrow">BNB TI 2027 · DESENVOLVIMENTO + INFRA</span><h2>Meu ciclo BNB</h2>
 <p>9 semanas · 5 sessões de 60 min e sábado de 90 min. Domingo livre.</p>
 <button class="primary" data-diag>Diagnóstico · 27 questões em 54 min</button>
 <details><summary>Já fiz o teste no HTML</summary><p>Use Exportar para OpenConcursos no arquivo original e selecione o JSON aqui. As 27 respostas serão registradas no histórico.</p><input type="file" accept=".json" id="bnb-import"></details>
 ${bnbDiagnosticReport([...(state.exams||[])].reverse().find(e=>e.result&&e.bnb?.code==="D"))}<h3>Próximas sessões</h3>${priority.length?'<p>Último treino BNB · erros e brancos pelo peso, chutes certos pela metade. Antecipe estes dois temas.</p>'+priority.slice(0,2).map(t=>line(Number(t.slice(1)))).join(''):'Comece pela primeira semana ou faça o diagnóstico.'}
 <p>10 min de revisão • 25 min de Gran ou guia • 20 min de questões • 5 min para analisar erros. Revise em 1, 7 e 21 dias. Sábado reserve 45 min para 20 questões, 35 para correção e 10 para planejar.</p>
 <p class="muted">Marcação semanal salva neste navegador. Resultados dos testes ficam no sistema.</p></section>
 ${bnbWeeks.map((w,i)=>`<details class="card" ${i===0?'open':''}><summary>Semana ${i+1} · ${['Fundamentos','Objetos e algoritmos','Métodos e requisitos','Testes e qualidade','Arquitetura','Entrega e programação','Modelagem e SQL','Transações e nuvem','Segurança e revisão'][i]}</summary>${w.map(line).join('')}</details>`).join('')}`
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
 if(input.dataset.done){
  const done=JSON.parse(localStorage.getItem('bnbWeeks')||'{}')
  done[input.dataset.done]=input.checked
  localStorage.setItem('bnbWeeks',JSON.stringify(done))
  document.querySelectorAll('[data-done]').forEach(x=>{if(x.dataset.done===input.dataset.done)x.checked=input.checked})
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
  const ids=bnbDraw(bnbPreset,f.get('mix').split(',').map(Number))
  bnbStart({ids,title:'BNB TI 2027 · Cenário '+bnbPreset,minutes:Number(f.get('duration')),bnb:{code:bnbPreset,weights:values('w'),minimum:values('min')}})
 }catch(e){$('#bnb-total').textContent=e.message}
})
