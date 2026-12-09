const fs=require('fs'),assert=require('node:assert/strict'),{JSDOM}=require('jsdom');
const dom=new JSDOM('<body></body>',{runScripts:'outside-only'}),w=dom.window;
w.esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const src=fs.readFileSync(__dirname+'/../sistema/bank.js','utf8');w.eval(src.slice(src.indexOf('function questionText('),src.indexOf('function questionBody(')));
const original=JSON.parse(fs.readFileSync(__dirname+'/../seeds/questoes.json','utf8')).find(q=>q.id==='cnu2024-bloco2-22'),before=JSON.stringify(original);
let html=w.questionText(original.prompt);w.document.body.innerHTML=html;
assert.ok(w.document.querySelectorAll('.question-paragraph').length>=2);assert.equal(w.document.querySelectorAll('pre').length,0);assert.match(w.document.body.textContent,/autenticação/);assert.match(w.document.body.textContent,/compreensão/);assert.match(w.document.body.textContent,/abrangente/);assert.match(w.document.body.textContent,/consistente/);assert.match(w.document.body.textContent,/integridade/);assert.match(w.document.body.textContent,/considerando/);assert.doesNotMatch(html,/au-\s*tenticação/);
w.document.body.innerHTML=w.questionText(original.options.A);assert.match(w.document.body.textContent,/forma simples e segura/);assert.equal(JSON.stringify(original),before);
for(const text of ['SELECT nome\nFROM pessoa\nWHERE ativo = 1;','function x() {\n  return 1;\n}','1. Primeiro\n2. Segundo','A | B\n1 | 2']){w.document.body.innerHTML=w.questionText(text);assert.equal(w.document.querySelector('pre').textContent,text)}
w.document.body.innerHTML=w.questionText('guarda-\nchuva e e-\nmail');assert.match(w.document.body.textContent,/guarda-chuva e e-mail/);
w.document.body.innerHTML=w.questionText('<img src=x onerror=alert(1)>\nTexto seguro');assert.equal(w.document.querySelector('img'),null);assert.match(w.document.body.textContent,/<img/);
const css=fs.readFileSync(__dirname+'/../sistema/workspace.css','utf8');const style=w.document.createElement('style');style.textContent=css;w.document.head.append(style);w.document.body.innerHTML='<div class="question-prompt">'+w.questionText(original.prompt)+'</div>';assert.equal(w.getComputedStyle(w.document.querySelector('.question-prompt')).whiteSpace,'normal');assert.equal(w.getComputedStyle(w.document.querySelector('.question-prompt')).maxWidth,'none');
console.log('Texto: questão CNU 22 fluida, sílabas recompostas, alternativas responsivas, blocos estruturados preservados e fonte intacta.');dom.window.close();
