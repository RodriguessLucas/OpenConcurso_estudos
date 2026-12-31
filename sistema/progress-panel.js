'use strict';
(()=>{
 const view=document.querySelector('#view');
 let period=7, page=0, week=null;
 const lookup=()=>new Map(state.questions.map(q=>[q.id,q]));
 function panel(){
  const questions=lookup(),start=after(1-period),end=day(),rows=state.attempts.filter(a=>a.date>=start&&a.date<=end&&(tab!=='trail'||a.trailPlan||a.bnbBatch));
  const groups=new Map(), dates=new Map();let hits=0;
  for(const a of rows){
   const q=questions.get(a.question),subject=q?.analysisClassification?.subject||group(q?.topic)||'Outros';
   const g=groups.get(subject)||[0,0],d=dates.get(a.date)||[0,0];g[+a.correct]++;d[+a.correct]++;groups.set(subject,g);dates.set(a.date,d);hits+=Number(a.correct)
  }
  const list=[...groups].sort((a,b)=>b[1][0]+b[1][1]-a[1][0]-a[1][1]),total=rows.length;
  page=Math.max(0,Math.min(page,Math.ceil(list.length/5)-1));
  const max=Math.max(1,...[...dates.values()].map(d=>d[0]+d[1]));
  const bars=Array.from({length:period},(_,i)=>{const dt=after(i+1-period),[e,c]=dates.get(dt)||[0,0];return '<span title="'+dt+' · '+c+' certas · '+e+' erradas" style="height:'+100*(c+e)/max+'%;background:linear-gradient(to top,#108771 '+100*c/(c+e||1)+'%,#d96459 0)"></span>'}).join('');
  return '<section class="card" id="progress-summary"><div class="row spread"><h2>'+ (tab==='trail'?'Desempenho na trilha':'Desempenho no período')+'</h2><select aria-label="Período de desempenho" data-metric-days>'+[7,14,30].map(n=>'<option '+(period===n?'selected':'')+' value="'+n+'">'+n+' dias</option>').join('')+'</select></div><p>'+total+' resoluções · '+hits+' certas · '+(total-hits)+' erradas · '+(total?Math.round(100*hits/total)+'% de acerto':'sem tentativas')+'</p><div class="metric-days">'+bars+'</div><small>'+start+' a '+end+' · verde: acertos · vermelho: erros</small>'+list.slice(page*5,page*5+5).map(([name,[e,c]])=>'<p>'+esc(name)+' · '+c+'/'+(e+c)+' <progress value="'+c+'" max="'+(e+c)+'"></progress></p>').join('')+(list.length>5?'<button data-mpage="-1" '+(!page?'disabled':'')+'>Anterior</button> <button data-mpage="1" '+((page+1)*5>=list.length?'disabled':'')+'>Próxima</button>':'')+'</section>'
 }
 function refresh(){
  if(!['home','reports','trail'].includes(tab)||!state?.questions)return;
  if(!view.querySelector('#progress-summary'))view.insertAdjacentHTML('afterbegin',panel());
  const weeks=[...view.querySelectorAll('.bnb-week')].filter(w=>w.querySelector('[id^="ciclo-dia-"]'));
  if(!weeks.length||weeks[0].dataset.weekReady)return;
  week=Math.min(weeks.length-1,week??Math.max(0,weeks.findIndex(w=>w.querySelector('[aria-current="date"]'))));
  weeks[0].insertAdjacentHTML('beforebegin','<label>Semana do cronograma <select data-week-picker>'+weeks.map((w,i)=>'<option value="'+i+'" '+(week===i?'selected':'')+'>Semana '+(i+1)+'</option>').join('')+'</select></label>');
  weeks.forEach((w,i)=>{w.hidden=i!==week;w.open=i===week;w.dataset.weekReady='1';
   const grid=document.createElement('div');grid.className='weekly-grid';w.append(grid);
   w.querySelectorAll('[id^="ciclo-dia-"]').forEach(d=>{grid.append(d);const date=cycleDate(cycleStart(),Number(d.id.split('-').pop()));d.dataset.reviewDay=date;
    for(const r of state.reviews.filter(r=>!r.done&&r.due===date)){
     d.insertAdjacentHTML('beforeend','<label draggable="true" data-review-move="'+esc(r.id)+'">Revisar · '+esc(topic(r.topic))+'<input aria-label="Reagendar revisão" type="date" value="'+date+'"></label>')
    }
   })
  })
 }
 async function move(id,due){if(!due||busy)return;await change(()=>{const r=state.reviews.find(r=>r.id===id&&!r.done);if(r)r.due=due})}
 view.addEventListener('change',e=>{
  if(e.target.matches('[data-week-picker]')){week=Number(e.target.value);view.querySelectorAll('.bnb-week[data-week-ready]').forEach((w,i)=>{w.hidden=i!==week;w.open=i===week})}
  if(e.target.matches('[data-metric-days]')){period=Number(e.target.value);page=0;view.querySelector('#progress-summary').outerHTML=panel()}
  if(e.target.closest('[data-review-move]'))move(e.target.closest('[data-review-move]').dataset.reviewMove,e.target.value)
 });
 view.addEventListener('click',e=>{if(e.target.dataset.mpage){page+=Number(e.target.dataset.mpage);view.querySelector('#progress-summary').outerHTML=panel()}});
 view.addEventListener('dragstart',e=>{const r=e.target.closest('[data-review-move]');if(r)e.dataTransfer.setData('application/x-oconcurso-review',r.dataset.reviewMove)});
 view.addEventListener('dragover',e=>{if(e.target.closest('[data-review-day]')&&e.dataTransfer.types.includes('application/x-oconcurso-review'))e.preventDefault()});
 view.addEventListener('drop',e=>{const d=e.target.closest('[data-review-day]'),id=e.dataTransfer.getData('application/x-oconcurso-review');if(d&&id){e.preventDefault();move(id,d.dataset.reviewDay)}});
 new MutationObserver(refresh).observe(view,{childList:true,subtree:true});refresh();
})();
