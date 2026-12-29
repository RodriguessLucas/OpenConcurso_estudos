let restorePreview=null,restorePayload='';
function generalSettingsView(){return `<section class="card"><span class="eyebrow">CONFIGURAÇÕES</span><h2>Seu espaço, protegido</h2><p>Banco, arquivos e conversas continuam neste computador. APIs externas podem consumir créditos do provedor.</p><div class="grid"><section><h3>Backup completo de estudos</h3><p>Inclui SQLite, conversas salvas no servidor, PDFs do acervo, mapas e referências particulares. Chaves, tokens e conexões ficam excluídos.</p><a class="primary ws-download" href="/api/backup/full" download>Baixar backup completo (.zip)</a><p class="muted">Até 300 MB descompactados. Guarde o pacote em local privado. Conversas antigas do navegador precisam ser importadas antes.</p></section><section><h3>Restaurar backup</h3><label>Pacote ZIP<input id="settings-restore" type="file" accept=".zip"></label>${restorePreview?`<p>${restorePreview.questions} questões · ${restorePreview.files} arquivos</p><p>${esc(restorePreview.notice)}</p><label class="inline-label"><input id="settings-reviewed" type="checkbox"> Entendo que o estado atual será substituído e uma cópia anterior será preservada</label><button id="settings-apply">Restaurar pacote conferido</button>`:''}</section></div><p role="status">${esc(wsNotice)}</p></section><section class="card"><h2>Aparência, navegação e atalhos</h2><button id="settings-theme">Alternar tema claro / escuro</button><button id="settings-nav">Expandir / recolher menu</button><label class="inline-label"><input id="settings-shortcuts" type="checkbox" ${localStorage.getItem('oc-shortcuts')!=='off'?'checked':''}> Habilitar atalhos do aplicativo</label><p><kbd>Ctrl/⌘ K</kbd> Navegar / procurar conteúdo · <kbd>Ctrl/⌘ Enter</kbd> Enviar no chat · <kbd>Esc</kbd> Fechar diálogo. Campos de texto preservam os atalhos normais de edição.</p><button id="settings-ai">Configurar provedores de IA</button><details><summary>Backup antigo de progresso</summary><p>O JSON antigo não contém todos os documentos ou conversas. Use apenas para compatibilidade.</p><button id="settings-old-export">Exportar progresso JSON</button><button id="settings-old-import">Importar progresso JSON</button></details></section>`}
function bindSettings(){bindMobileSettings();$('#settings-theme').onclick=()=>$('#theme-toggle').click();$('#settings-nav').onclick=()=>$('#nav-collapse').click();$('#settings-shortcuts').onchange=e=>localStorage.setItem('oc-shortcuts',e.target.checked?'on':'off');$('#settings-ai').onclick=()=>navigate('ai');$('#settings-old-export').onclick=()=>$('#export').click();$('#settings-old-import').onclick=()=>$('#import').click();$('#settings-restore').onchange=async e=>{const f=e.target.files[0];if(!f)return;wsRun(async()=>{if(f.size>85000000)throw Error('Pacote excede 85 MB compactados.');restorePayload=await new Promise((res,rej)=>{const reader=new FileReader();reader.onload=()=>res(reader.result.split(',')[1]);reader.onerror=rej;reader.readAsDataURL(f)});restorePreview=await api('/api/backup/restore',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({base64:restorePayload})});wsNotice='Pacote validado. Confira o escopo antes de restaurar.'})};if($('#settings-apply'))$('#settings-apply').onclick=()=>wsRun(async()=>{if(!$('#settings-reviewed').checked)throw Error('Confirme a substituição antes de restaurar.');if(conversationBusy.size)throw Error('Aguarde as conversas em andamento.');const r=await api('/api/backup/restore',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({base64:restorePayload,reviewed:true})});restorePayload='';restorePreview=null;alert(r.notice);location.reload()})}
function settingsView(){
 const general=generalSettingsView();
 if(!['127.0.0.1:8765','localhost:8765'].includes(location.host))return general;
 return `<div class="row" id="settings-tabs"><button class="primary" aria-pressed="true">Geral e backup</button><button aria-pressed="false">Acesso pelo celular</button></div>
 <div id="settings-general">${general}</div>
 <section id="settings-mobile" class="card" hidden><span class="eyebrow">BNB LINK · ACESSO TEMPORÁRIO</span>
 <h2>Estude pelo celular</h2><p>O link passa pela Cloudflare e exige usuário e senha. Mantenha este PC ligado com o Docker Desktop e o oConcurso abertos. Quem tiver os dados poderá alterar seu progresso e usar sua IA.</p>
 <p role="status" id="mobile-status"></p>
 <div id="mobile-access" hidden>
 <label>Link para o navegador<input id="mobile-url" readonly></label>
 <div class="row"><button id="mobile-copy">Copiar link</button><span>Usuário <b>lucas</b></span></div>
 <label>Senha temporária<input id="mobile-pass" readonly type="password" autocomplete="off" placeholder="Oculta"></label>
 <button id="mobile-reveal">Mostrar senha</button>
 <p>Envie o link e a senha separadamente. Ao desligar e abrir novamente, ambos mudam.</p></div>
 <div class="row"><button class="primary" id="mobile-start" hidden>Abrir túnel</button><button id="mobile-stop" hidden>Desligar acesso</button><button id="mobile-refresh">Atualizar status</button></div></section>`;
}
function bindMobileSettings(){
 const tabs=$('#settings-tabs');if(!tabs)return;
 const panel=$('#settings-mobile'),msg=$('#mobile-status'),pass=$('#mobile-pass'),reveal=$('#mobile-reveal');
 function hide(){pass.value='';pass.type='password';reveal.textContent='Mostrar senha'}
 async function request(action){
  hide();msg.textContent=({start:'Abrindo o túnel protegido…',stop:'Desligando…',reveal:'Consultando senha…'})[action]||'Verificando acesso…';
  panel.querySelectorAll('button').forEach(b=>b.disabled=true);
  try{
   const r=await fetch('/api/mobile-link',{method:'POST',headers:{'X-Local-Settings':'1'},body:action});
   const d=await r.json();if(!r.ok)throw Error(d.error);
   if(!panel.isConnected||panel.hidden)return;
   $('#mobile-access').hidden=!d.active;$('#mobile-start').hidden=d.active;$('#mobile-stop').hidden=!d.active&&!d.partial;
   $('#mobile-url').value=d.url||'';
   msg.textContent=d.active?'Acesso ativo até '+new Date(d.expires).toLocaleString('pt-BR'):d.partial?'Sessão incompleta ou expirada. Abra novamente ou desligue.':'Acesso desligado. A sessão dura até 12 horas.';
   if(d.password){pass.value=d.password;pass.type='text';reveal.textContent='Ocultar senha';setTimeout(hide,60000)}
  }catch(e){msg.textContent=e.message;panel.querySelector('#mobile-stop').hidden=false}
  finally{panel.querySelectorAll('button').forEach(b=>b.disabled=false)}
 }
 Array.from(tabs.children).forEach((button,i)=>button.onclick=()=>{
  for(const b of tabs.children){b.classList.toggle('primary',b===button);b.setAttribute('aria-pressed',String(b===button))}
  $('#settings-general').hidden=!!i;panel.hidden=!i;hide();if(i)request('status')
 });
 for(const action of ['start','stop','refresh'])$('#mobile-'+action).onclick=()=>request(action==='refresh'?'status':action);
 reveal.onclick=()=>pass.value?hide():request('reveal');
 $('#mobile-copy').onclick=async()=>{const url=$('#mobile-url');try{await navigator.clipboard.writeText(url.value);msg.textContent='Link copiado sem a senha.'}catch{url.select();msg.textContent='Copie o link selecionado.'}};
}
