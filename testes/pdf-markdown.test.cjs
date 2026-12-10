const fs=require('fs'),assert=require('node:assert/strict'),{JSDOM}=require('jsdom');
const dom=new JSDOM('<!doctype html><div id="message"></div><input id="draft" value="rascunho preservado"><div id="materials"></div>',{runScripts:'outside-only'}),w=dom.window;
w.esc=value=>String(value??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');w.$=s=>w.document.querySelector(s);let tick,requests=[];
w.setInterval=f=>{tick=f};w.HTMLDialogElement.prototype.showModal=function(){this.open=true};w.HTMLDialogElement.prototype.close=function(){this.open=false};
w.library=[{title:'Material',path:'acervo/abc/original.pdf',format:'pdf',conversion:{status:'queued'}}];
w.api=async(url,options)=>{requests.push({url,body:options&&JSON.parse(options.body)});if(!options)return [{...w.library[0],conversion:{status:'completed',path:'acervo/markdown/'+'a'.repeat(64)+'/documento.md'}}];return {title:'Material',path:'acervo/markdown/'+'a'.repeat(64)+'/documento.md',markdown:'# Página 1\n\n**Texto**\n\n<script>alert(1)</script><img src=x onerror=alert(1)>',truncated:true}};
for(const f of ['vendor/marked.umd.js','vendor/purify.min.js','markdown.js','pdf-markdown.js'])w.eval(fs.readFileSync(__dirname+'/../sistema/'+f,'utf8'));
async function main(){
 w.render=()=>{};w.state={topics:[]};w.toolbar=()=>'';w.matches=()=>true;w.filter='';w.empty=()=>'';w.eval(fs.readFileSync(__dirname+'/../sistema/study.js','utf8'));assert.match(w.books(),/data-pdf-status/);assert.match(w.books(),/fila para Markdown/);

 w.document.querySelector('#materials').innerHTML=w.pdfMaterialStatus(w.library[0]);assert.match(w.document.querySelector('[role=status]').textContent,/fila/);assert.equal(w.document.querySelector('[data-pdf-open]'),null);
 await tick();await new Promise(r=>setTimeout(r,0));assert.equal(w.document.querySelector('#draft').value,'rascunho preservado');assert.match(w.document.querySelector('[role=status]').textContent,/pronto/);assert.ok(w.document.querySelector('a[download]').href.endsWith('/documento.md'));
 w.document.querySelector('[data-pdf-open]').click();await new Promise(r=>setTimeout(r,0));const dialog=w.document.querySelector('dialog');assert.ok(dialog.open);assert.equal(dialog.querySelector('h1').textContent,'Página 1');assert.equal(dialog.querySelector('strong').textContent,'Texto');assert.equal(dialog.querySelector('script,img,[onerror]'),null);assert.match(dialog.querySelector('.notice').textContent,/limitada/);assert.equal(requests.at(-1).body.action,'markdown-preview');dialog.querySelector('[data-pdf-close]').click();assert.equal(dialog.open,false);
 w.document.querySelector('#materials').innerHTML=w.pdfMaterialStatus({...w.library[0],conversion:{status:'error',error:'Falhou'}});w.document.querySelector('[data-pdf-retry]').click();await new Promise(r=>setTimeout(r,0));assert.ok(requests.some(x=>x.body?.action==='markdown-retry'));assert.equal(w.pdfMaterialStatus({format:'txt'}),'');
 console.log('PDF Markdown: fila, atualização sem perder formulário, leitor seguro, download e nova tentativa.');dom.window.close();
}main().catch(e=>{console.error(e);dom.window.close();process.exitCode=1});
