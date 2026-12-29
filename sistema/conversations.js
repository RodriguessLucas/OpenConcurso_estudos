/* A compact chat surface; study actions share the same durable message pipeline. */
let conversationDialog=null,conversationOpener=null,conversationPopupLoading=false;
let conversations=[],conversationId='',conversationData=null,conversationDrafts={};
let conversationBusy=new Set(),conversationNotice='',conversationMaterial='',conversationContext={};
let conversationMaterials={},conversationPhases=new Map(),conversationActionKinds=new Map(),conversationCreating=false;
let conversationClosed=new Set();
try{const saved=JSON.parse(localStorage.getItem('oc-closed-conversation-tabs')||'[]');if(Array.isArray(saved))conversationClosed=new Set(saved.filter(id=>typeof id==='string'))}catch{}
function conversationIcon(name){
 const paths={chat:'M4 4h16v12H9l-5 4V4Zm4 5h8m-8 3h5',plus:'M12 5v14M5 12h14',close:'m6 6 12 12M6 18 18 6',send:'m5 12 7-7 7 7M12 5v15',attach:'m8 13 6-6a3 3 0 0 1 4 4l-8 8a5 5 0 0 1-7-7l9-9',more:'M5 12h.1M12 12h.1M19 12h.1'};
 return `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${paths[name]||paths.chat}"/></svg>`;
}
function conversationSpinner(label){return `<span class="conv-spinner" aria-hidden="true"></span><span>${esc(label)}</span>`}
function conversationSaveClosed(){try{localStorage.setItem('oc-closed-conversation-tabs',JSON.stringify([...conversationClosed]))}catch{}}
function conversationRemember(){
 const input=$('#conv-input');if(input&&conversationId)conversationDrafts[conversationId]=input.value;
 const material=$('#conv-material');if(material&&conversationId)conversationMaterials[conversationId]=material.value;
}
function conversationRefresh(){
 if(!conversationDialog?.open){if(tab==='conversations')render();return}
 const focused=document.activeElement,field=focused?.id,start=focused?.selectionStart,end=focused?.selectionEnd;
 const log=conversationDialog.querySelector('.conv-log');
 const follow=!log||log.scrollHeight-log.scrollTop-log.clientHeight<80,scroll=log?.scrollTop||0;
 const openDetails=[...conversationDialog.querySelectorAll('details[id][open]')].map(e=>e.id);
 conversationDialog.innerHTML=conversationsView();bindConversations();
 for(const id of openDetails){const el=document.getElementById(id);if(el&&conversationDialog.contains(el))el.open=true}
 const nextLog=conversationDialog.querySelector('.conv-log');if(nextLog)nextLog.scrollTop=follow?nextLog.scrollHeight:scroll;
 const next=field&&document.getElementById(field);
 if(next&&conversationDialog.contains(next)){next.focus();if(typeof start==='number'&&next.setSelectionRange)next.setSelectionRange(start,end)}
}
async function openConversationPopup(load=true){
 if(tab==='exams'&&currentExam()?.status==='active')return;
 if(!conversationDialog){
  conversationDialog=document.createElement('dialog');conversationDialog.id='conversation-popup';conversationDialog.setAttribute('aria-labelledby','conversation-popup-title');document.body.append(conversationDialog);
  conversationDialog.addEventListener('close',()=>{conversationRemember();chatLaunch.hidden=false;chatLaunch.setAttribute('aria-expanded','false');if(conversationOpener?.isConnected)conversationOpener.focus()});
 }
 if(!conversationDialog.open){conversationOpener=document.activeElement;conversationDialog.innerHTML=conversationsView();conversationDialog.showModal();chatLaunch.hidden=true;chatLaunch.setAttribute('aria-expanded','true');bindConversations()}
 if(load&&!conversationPopupLoading){
  conversationPopupLoading=true;conversationRefresh();
  try{if(!wsLoaded)await wsFetch();await conversationsLoad();if(!conversationData){const first=conversations.find(c=>!c.archived_at&&!conversationClosed.has(c.id));if(first)await conversationOpen(first.id);else if(!conversations.some(c=>!c.archived_at))await conversationNew()}}
  catch(e){conversationNotice=e.message}finally{conversationPopupLoading=false}
 }
 conversationRefresh();conversationDialog.querySelector('#conv-input')?.focus();
}
async function conversationsLoad(){conversations=(await wsApi({action:'chat-list'})).conversations}
async function conversationOpen(cid){
 conversationRemember();conversationClosed.delete(cid);conversationSaveClosed();conversationId=cid;conversationData=null;conversationRefresh();
 const loaded=await wsApi({action:'chat-get',id:cid});if(conversationId!==cid)return;conversationData=loaded;conversationRefresh();
}
async function conversationNew(title='Nova conversa'){
 if(conversationCreating)return;conversationRemember();conversationCreating=true;conversationRefresh();
 try{const r=await wsApi({action:'chat-new',plan:workspace.activePlan||null,title});await conversationsLoad();await conversationOpen(r.conversation.id)}finally{conversationCreating=false;conversationRefresh();conversationDialog?.querySelector('#conv-input')?.focus()}
}
async function conversationCloseTab(cid){
 conversationRemember();const visible=conversations.filter(c=>!c.archived_at&&!conversationClosed.has(c.id)),index=visible.findIndex(c=>c.id===cid);if(index<0)return;
 conversationClosed.add(cid);conversationSaveClosed();
 if(cid===conversationId){const next=visible[index+1]||visible[index-1];conversationId='';conversationData=null;if(next)await conversationOpen(next.id)}
 conversationRefresh();const target=[...document.querySelectorAll('[data-conv-open]')].find(b=>b.dataset.convOpen===conversationId);(target||$('#conv-new'))?.focus();
}
async function conversationPersist(data){
 const r=await wsApi({action:'chat-save',id:data.conversation.id,revision:data.conversation.revision,messages:data.messages});data.conversation=r.conversation;
 if(conversationId===r.conversation.id)conversationData=data;return r;
}
function conversationActionButtons(message){
 if(!Array.isArray(message.meta?.actions))return '';const index=conversationData.messages.indexOf(message),busy=conversationBusy.has(conversationId);
 return `<div class="conv-result-actions">${message.meta.actions.slice(0,10).map((a,i)=>a&&['questions','exam','navigate','report','review_generated'].includes(a.type)?`<button type="button" data-message="${index}" data-conversation-action="${i}" ${busy?'disabled':''}>${busy&&conversationActionKinds.get(conversationId)==='result:'+index+':'+i?conversationSpinner('Abrindo…'):esc(a.label||'Abrir resultado')}</button>`:'').join('')}</div>`;
}
function conversationOptions(){
 const busy=conversationBusy.has(conversationId),disabled=busy?'disabled':'';
 return `<details id="conv-options" class="conv-options"><summary aria-label="Histórico e opções">${conversationIcon('more')}<span>Histórico e opções</span></summary><div class="conv-options-panel">${conversationData?`<div class="conv-manage"><button id="conv-rename" ${disabled}>${busy&&conversationActionKinds.get(conversationId)==='rename'?conversationSpinner('Renomeando…'):'Renomear'}</button><button id="conv-archive" ${disabled}>${busy&&conversationActionKinds.get(conversationId)==='archive'?conversationSpinner('Arquivando…'):'Arquivar'}</button><button id="conv-clear" ${disabled}>${busy&&conversationActionKinds.get(conversationId)==='clear'?conversationSpinner('Limpando…'):'Limpar conversa'}</button></div>`:''}${conversations.filter(c=>!c.archived_at&&conversationClosed.has(c.id)).map(c=>`<p>${esc(c.title)} <button type="button" data-conv-reopen="${c.id}">Reabrir</button></p>`).join('')}${conversations.filter(c=>c.archived_at).map(c=>`<p>${esc(c.title)} <button data-conv-restore="${c.id}">Restaurar</button></p>`).join('')}<button id="conv-import-legacy" ${busy?'disabled':''}>Importar conversas antigas</button></div></details>`;
}
function conversationsView(){
 const d=conversationData,cid=conversationId,busy=conversationBusy.has(cid),phase=conversationPhases.get(cid)||'Preparando resposta…';
 const material=conversationMaterials[cid]||'';
 return `<section class="card conversation-surface conv-simple"><header class="conv-topbar"><div><h2 id="conversation-popup-title">Assistente de estudos</h2></div><div class="conv-header-actions"><button id="conv-new" type="button" class="conv-icon" aria-label="Nova conversa" title="Nova conversa" ${conversationCreating?'disabled':''}>${conversationCreating?conversationSpinner(''):conversationIcon('plus')}</button><button id="conv-popup-close" type="button" class="conv-icon" aria-label="Fechar conversa" title="Fechar">${conversationIcon('close')}</button></div></header>
 <div class="conv-tabs" role="tablist" aria-label="Conversas">${conversations.filter(c=>!c.archived_at&&!conversationClosed.has(c.id)).map(c=>`<div class="conv-tab ${cid===c.id?'active':''}" role="presentation"><button role="tab" aria-selected="${cid===c.id}" data-conv-open="${c.id}">${esc(c.title)}${conversationBusy.has(c.id)?'<span class="conv-tab-dot" aria-label="Processando"></span>':''}</button><button type="button" class="conv-tab-close" data-conv-close="${c.id}" aria-label="Fechar aba: ${esc(c.title)}" title="Fechar aba (histórico preservado)">${conversationIcon('close')}</button></div>`).join('')}</div>
 ${conversationNotice?`<p class="conv-notice" role="alert">${esc(conversationNotice)}</p>`:''}
 <div class="conv-log" role="log" aria-label="Histórico da conversa" aria-busy="${busy||conversationPopupLoading||!!cid&&!d}">${d?.messages.length?d.messages.map(m=>`<article class="chat-bubble ${m.role==='user'?'from-user':'from-ai'}"><span class="conv-speaker">${m.role==='user'?'Você':m.role==='notice'?'Aviso':'Assistente'}</span><div class="markdown">${renderMarkdown(m.content)}</div>${conversationActionButtons(m)}</article>`).join(''):conversationPopupLoading||cid&&!d?`<div class="conv-loading" role="status">${conversationSpinner('Carregando conversa…')}</div>`:`<div class="conv-welcome"><h3>Como posso ajudar?</h3><p>Peça questões, tire dúvidas ou escolha uma ação abaixo.</p>${!cid?'<p>Use + para iniciar ou reabra uma conversa no histórico.</p>':''}</div>`}${busy?`<div class="conv-loading conv-working" role="status">${conversationSpinner(phase)}</div>`:''}</div>
 ${d?`<div class="conv-compose"><div class="conv-quick-actions" aria-label="Ações de estudo"><button type="button" id="conv-select" data-conv-quick="select" ${busy?'disabled':''}>${busy&&conversationActionKinds.get(cid)==='select'?conversationSpinner('Selecionando…'):'Selecionar questões'}</button><button type="button" id="conv-errors" data-conv-quick="errors" ${busy?'disabled':''}>${busy&&conversationActionKinds.get(cid)==='errors'?conversationSpinner('Gerando…'):'Treinar meus erros'}</button><button type="button" id="conv-organize" data-conv-quick="organize" ${busy?'disabled':''}>${busy&&conversationActionKinds.get(cid)==='organize'?conversationSpinner('Preparando…'):'Organizar conteúdos'}</button><button type="button" id="conv-import-file" data-conv-quick="import" ${busy?'disabled':''}>${busy&&conversationActionKinds.get(cid)==='import'?conversationSpinner('Preparando…'):'Importar arquivo'}</button><button type="button" id="conv-deepseek" title="Copia só o texto digitado. Cole no site para enviar.">Copiar para DeepSeek</button></div><div role="status" id="conv-copy-status"></div><form id="conv-form"><label class="sr-only" for="conv-input">Sua mensagem</label><div class="conv-input-box"><textarea id="conv-input" name="message" maxlength="6000" rows="2" required placeholder="Peça um simulado, consulte seu desempenho ou gere novas questões…">${esc(conversationDrafts[cid]||'')}</textarea><button type="submit" id="conv-send" class="primary conv-icon" aria-label="${busy?'Processando pedido':'Enviar mensagem'}" title="Enviar · Enter (Shift+Enter para nova linha)" ${busy||!String(conversationDrafts[cid]||'').trim()?'disabled':''}>${busy?conversationSpinner(''):conversationIcon('send')}</button></div></form><div class="conv-compose-bottom"><details id="conv-attachment" class="conv-attachment"><summary>${conversationIcon('attach')}<span>${material?'Referência selecionada':'Referência'}</span></summary><label>Material da biblioteca<select id="conv-material"><option value="">Sem referência específica</option>${library.filter(m=>m.path&&m.status==='baixado').map(m=>`<option value="${esc(m.path)}" ${material===m.path?'selected':''}>${esc(m.title)}</option>`).join('')}</select></label></details>${conversationOptions()}</div></div>`:conversationOptions()}</section>`;
}
// Persist both sides of an action in its own conversation. Never navigate another tab on completion.
async function conversationRun(message,task,{reset=false,kind='text'}={}){
 const d=conversationData,cid=conversationId;if(!d||conversationBusy.has(cid))return;
 conversationRemember();conversationBusy.add(cid);conversationActionKinds.set(cid,kind);conversationPhases.set(cid,'Enviando pedido…');conversationNotice='';
 const previous=d.messages.filter(m=>['user','assistant'].includes(m.role)).slice(-12).map(m=>({role:m.role,content:m.content.slice(0,12000)}));
 if(reset)d.messages=[];
 const material=conversationMaterials[cid]||'',context=conversationContext[cid]||d.messages.find(m=>m.meta?.context)?.meta.context||{};
 d.messages.push({role:'user',content:message,meta:{material}});const log=conversationDialog?.querySelector('.conv-log');if(log)log.scrollTop=log.scrollHeight;conversationRefresh();let after=null;
 try{
  await conversationPersist(d);conversationPhases.set(cid,'Processando pedido…');if(conversationId===cid)conversationRefresh();
  const r=await task({d,cid,previous,context,material});after=r.after;
  d.messages.push({role:r.role||'assistant',content:r.response||'Pronto.',meta:{run:r.id,references:r.references||[],actions:r.actions||[]}});
  await conversationPersist(d);
 }catch(e){
  after=null;d.messages.push({role:'notice',content:'Não foi possível concluir: '+e.message});
  try{await conversationPersist(d)}catch{if(conversationId===cid)conversationNotice='Não foi possível salvar a conversa. Reabra antes de tentar novamente.'}
 }finally{conversationBusy.delete(cid);conversationPhases.delete(cid);conversationActionKinds.delete(cid);if(conversationId===cid)conversationRefresh()}
 if(after&&conversationId===cid&&conversationDialog?.open){try{await after()}catch(e){conversationNotice=e.message;conversationRefresh()}}
}
async function conversationSend(messageOverride=null,kind='text'){
 const message=String(messageOverride??$('#conv-input')?.value??'').trim();if(!message||!conversationData||conversationBusy.has(conversationId))return;
 if(kind==='text')conversationDrafts[conversationId]='';
 // Read the typed value before a render and then clear only the submitted draft.
 const input=$('#conv-input');if(kind==='text'&&input)input.value='';
 return conversationRun(message,async({context,material,previous,cid,d})=>{
  if(kind==='text'&&typeof bnbChat==='function'){const local=bnbChat(message);if(local)return local}
  if(kind==='organize')return {response:'Pronto! Abra seu programa para organizar os conteúdos e conferir as associações.',actions:[{type:'navigate',destination:'workspace',label:'Organizar conteúdos'}]};
  if(kind==='import')return {response:'Pronto! Escolha o arquivo na página de importação. Depois você poderá associá-lo ao conteúdo.',actions:[{type:'navigate',destination:'ingest',label:'Importar arquivo'}]};
  if(kind==='errors'){
   conversationPhases.set(cid,'Gerando questões pelos seus erros…');if(conversationId===cid)conversationRefresh();
   const r=await api('/api/ai',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action:'generate',count:3,difficulty:'Mista',useErrors:true,instruction:message,topic:context.topic||''})});
   if(!r.questions?.length)throw Error(r.validationError||'O provedor não retornou questões estruturadas.');
   return {response:`Preparei ${r.questions.length} questões para o banco próprio. Confira a revisão antes de salvar.`,actions:[{type:'review_generated',label:'Revisar questões geradas',generated:r}]};
  }
  return api('/api/ai',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action:'assistant',plan:d.conversation.plan_id||workspace.activePlan||'',baseAction:context.mode==='classify'?'classify':context.question?'explain':'ask',question:context.question||'',topic:context.topic||'',instruction:message,material,messages:previous})});
 },{kind});
}
async function conversationExecute(index,actionIndex){
 const action=conversationData?.messages[index]?.meta?.actions?.[actionIndex];if(!action||conversationBusy.has(conversationId))return;
 await conversationRun(action.label||'Abrir resultado',async()=>{
  let destination=null,ids=[];
  if(['questions','exam'].includes(action.type)){
   if(action.type==='exam'&&state.exams.some(e=>e.status==='active'))throw Error('Finalize o simulado em andamento antes de preparar outro.');
   const requested=[...new Set(Array.isArray(action.ids)?action.ids:[])],known=new Set(state.questions.filter(q=>!q.annulled&&['A','B','C','D','E','Certo','Errado'].includes(q.answer)).map(q=>q.id));ids=requested.filter(id=>known.has(id));if(ids.length!==requested.length)throw Error('A seleção mudou: há questões removidas ou anuladas. Peça uma nova seleção ao chat.');
   if(!ids.length)throw Error('As questões desta seleção não estão mais disponíveis.');destination=action.type==='exam'?'exams':'questions';
  }else if(action.type==='report'){destination='reports';
  }else if(action.type==='navigate'&&['workspace','reviews','errors','ingest','settings','reports','trail','history','library','exams','questions'].includes(action.destination))destination=action.destination;
  else if(action.type==='review_generated'&&action.generated?.questions)return {response:'Os rascunhos estão prontos para abrir na revisão.',after:async()=>{await openQualityReview(action.generated);conversationDialog.close()}};
  else throw Error('Ação não disponível.');
  return {response:ids.length?`A seleção de ${ids.length} questões está pronta. Abrindo a página solicitada.`:'Pronto! Abrindo a página solicitada.',after:()=>{
   if(ids.length){bankFilters={text:'',board:'',institute:'',year:'',subject:'',exam:'',type:'',status:'',annulled:'no',ids,selectionLabel:action.query||'Seleção do assistente'};const selected=state.questions.filter(q=>ids.includes(q.id)).map(metadata);for(const key of ['institute','board','year']){const values=[...new Set(selected.map(q=>String(q[key]||'')))];if(values.length&&values.every(Boolean))bankFilters[key]=values.length===1?values[0]:values}bankFilters.origin=[...new Set(selected.map(q=>q.official?'official':q.aiGenerated?'ai':q.imported?'imported':'manual'))];bankPage=0;if(action.type==='exam'){examId=null;examFormDraft=null;examAssistantDraft={...(action.setup||{}),ids,distribution:action.distribution||[],query:action.query||''}}}
   if(action.type==='report'){reportStart=action.from||'';reportEnd=action.to||'';reportContext=Array.isArray(action.ids)?{ids:action.ids.filter(id=>state.questions.some(q=>q.id===id)),label:action.scope||'Recorte do chat'}:null}
   if(action.bnbCode && destination==='exams'){examId=null;bnbPreset=action.bnbCode;bnbOpen=true}
   if(action.bnbCycle && destination==='trail')trailPanel='cycle';
   conversationDialog.close();navigate(destination);$('#title').setAttribute('tabindex','-1');$('#title').focus();
  }};
 },{kind:'result:'+index+':'+actionIndex});
}
function bindConversations(){
 const wrap=fn=>async()=>{try{await fn()}catch(e){conversationNotice=e.message}finally{conversationRefresh()}};
 $('#conv-new').onclick=wrap(()=>conversationNew());$('#conv-popup-close').onclick=()=>conversationDialog.close();
 document.querySelectorAll('[data-conv-close]').forEach(b=>b.onclick=wrap(()=>conversationCloseTab(b.dataset.convClose)));
 document.querySelectorAll('[data-conv-reopen]').forEach(b=>b.onclick=wrap(()=>conversationOpen(b.dataset.convReopen)));
 document.querySelectorAll('[data-conv-open]').forEach(b=>{
  b.onclick=wrap(()=>conversationOpen(b.dataset.convOpen));b.onkeydown=e=>{if(!['ArrowLeft','ArrowRight'].includes(e.key))return;e.preventDefault();const all=[...document.querySelectorAll('[data-conv-open]')],i=all.indexOf(b),next=all[(i+(e.key==='ArrowRight'?1:-1)+all.length)%all.length];next.focus();next.click()};
 });
 document.querySelectorAll('[data-conversation-action]').forEach(b=>b.onclick=()=>conversationExecute(Number(b.dataset.message),Number(b.dataset.conversationAction)));
 document.querySelectorAll('[data-conv-restore]').forEach(b=>b.onclick=wrap(async()=>{const c=conversations.find(c=>c.id===b.dataset.convRestore);await conversationOpen(c.id);await conversationRun('Restaure esta conversa.',async({d,cid})=>{const r=await wsApi({action:'chat-update',id:cid,title:c.title,restore:true});d.conversation=r.conversation;await conversationsLoad();return {response:'Conversa restaurada.'}},{kind:'restore'})}));
 if(conversationData){
  $('#conv-input').oninput=e=>{conversationDrafts[conversationId]=e.target.value;$('#conv-send').disabled=conversationBusy.has(conversationId)||!e.target.value.trim()};
  $('#conv-material').onchange=e=>{conversationMaterials[conversationId]=e.target.value;$('#conv-attachment').open=false;conversationRefresh();$('#conv-input')?.focus()};
  $('#conv-input').onkeydown=e=>{if(localStorage.getItem('oc-shortcuts')!=='off'&&e.key==='Enter'&&!e.isComposing&&(!e.shiftKey||e.ctrlKey||e.metaKey)){e.preventDefault();conversationSend()}};
  $('#conv-deepseek').onclick=async()=>{
   const input=$('#conv-input'),status=$('#conv-copy-status');
   if(!input.value.trim()){status.textContent='Digite a pergunta para copiar.';input.focus();return}
   try{
    await navigator.clipboard.writeText(input.value);
    status.textContent='Só a pergunta foi copiada. Cole no site para enviar. ';
   }catch{
    input.focus();input.select();status.textContent='Copie manualmente o texto selecionado. ';
   }
   const link=document.createElement('a');
   link.href='https://chat.deepseek.com/';link.rel='noopener noreferrer';link.target='_blank';link.textContent='Abrir DeepSeek';
   status.append(link);
  };
  $('#conv-form').onsubmit=e=>{e.preventDefault();conversationSend()};
  $('#conv-select').onclick=()=>conversationSend('Selecione 5 questões para treino.','select');
  $('#conv-errors').onclick=()=>conversationSend('Crie três questões inéditas de concurso com base nos meus erros.','errors');
  $('#conv-organize').onclick=()=>conversationSend('Quero organizar meus conteúdos e associar os materiais.','organize');
  $('#conv-import-file').onclick=()=>conversationSend('Quero importar um arquivo para minha biblioteca.','import');
  $('#conv-rename').onclick=()=>wsForm('Renomear conversa',`<label>Título<input name="title" value="${esc(conversationData.conversation.title)}" required></label>`,async form=>{
   const title=String(form.get('title')).trim();await conversationRun('Renomeie esta conversa para “'+title+'”.',async({d,cid})=>{const r=await wsApi({action:'chat-update',id:cid,title});d.conversation=r.conversation;await conversationsLoad();return {response:'Conversa renomeada para “'+title+'”.'}},{kind:'rename'});
  });
  $('#conv-clear').onclick=()=>{if(confirm('Limpar as mensagens anteriores? Salve um backup antes se precisar recuperá-las.'))conversationRun('Limpe as mensagens anteriores desta conversa.',async()=>({response:'Conversa limpa. Podemos começar novamente.'}),{reset:true,kind:'clear'})};
  $('#conv-archive').onclick=()=>conversationRun('Arquive esta conversa.',async({d,cid})=>{const r=await wsApi({action:'chat-update',id:cid,title:d.conversation.title,archive:true});d.conversation=r.conversation;return {response:'Conversa arquivada. Ela permanece disponível no histórico.',after:async()=>{conversationId='';conversationData=null;await conversationsLoad();conversationRefresh()}}},{kind:'archive'});
 }
 $('#conv-import-legacy').onclick=wrap(async()=>{
  if(!conversationData)await conversationNew('Importação de conversas');
  await conversationRun('Importe minhas conversas antigas deste navegador.',async()=>{
   const cache=JSON.parse(localStorage.getItem('oconcurso-ai-chats-v1')||'{}');let count=0;
   for(const [key,value] of Object.entries(cache)){if(!Array.isArray(value.messages)||!value.messages.length)continue;const r=await wsApi({action:'chat-new',title:'Importada · '+key.slice(0,80)});await wsApi({action:'chat-save',id:r.conversation.id,revision:r.conversation.revision,messages:value.messages.filter(m=>['user','assistant','notice'].includes(m.role)&&typeof m.content==='string')});count++}
   await conversationsLoad();return {response:count+' conversas importadas. O cache original foi preservado.'};
  });
 });
}
openAIChat=async function(questionId='',mode='ask',topicId=''){
 if(tab==='exams'&&currentExam()?.status==='active')return;
 try{await wsFetch();await conversationNew(questionId?'Questão · '+(state.questions.find(q=>q.id===questionId)?.official_number||'estudo'):topicId?'Conteúdo · '+topic(topicId):'Nova conversa');conversationContext[conversationId]={question:questionId,topic:topicId,mode};
  if(questionId||topicId){conversationData.messages.push({role:'notice',content:questionId?'Contexto: '+(state.questions.find(q=>q.id===questionId)?.source||'questão selecionada'):'Contexto: '+topic(topicId),meta:{context:conversationContext[conversationId]}});await conversationPersist(conversationData)}await openConversationPopup(false);if(mode==='errors')await conversationSend('Crie três questões inéditas de concurso com base nos meus erros.','errors');else if(questionId)await conversationSend(mode==='classify'?'Analise a disciplina, o assunto e a dificuldade desta questão.':'Explique esta questão e todas as alternativas.');else if(topicId)await conversationSend('Ajude-me a estudar o conteúdo '+topic(topicId)+'.');
 }catch(e){$('#message').textContent=e.message}
};
chatLaunch.innerHTML=conversationIcon('chat');chatLaunch.title='Conversar com IA';chatLaunch.setAttribute('aria-label','Conversar com IA');chatLaunch.setAttribute('aria-haspopup','dialog');chatLaunch.onclick=()=>openConversationPopup();
const conversationNavigateBase=navigate;navigate=function(next){if(next==='conversations'){openConversationPopup();return}conversationNavigateBase(next)};
