const fs=require('fs'),assert=require('node:assert/strict'),{JSDOM}=require('jsdom');
const dom=new JSDOM('<!doctype html>',{runScripts:'outside-only'});const w=dom.window;
w.esc=value=>String(value??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
for(const file of ['vendor/marked.umd.js','vendor/purify.min.js','markdown.js'])w.eval(fs.readFileSync(__dirname+'/../sistema/'+file,'utf8'));
let html=w.renderMarkdown('## Gabarito: **Certo**\n\n- Alternativa *correta*\n- Outra alternativa\n\n```sql\nSELECT * FROM tabela WHERE x < 10;\n```\n\n| A | B |\n|---|---|\n| 1 | 2 |');
let output=w.document.createElement('div');output.innerHTML=html;assert.equal(output.querySelector('h2 strong').textContent,'Certo');assert.equal(output.querySelectorAll('li').length,2);assert.ok(output.querySelector('pre code').textContent.includes('x < 10'));assert.equal(output.querySelectorAll('table tbody td').length,2);
for(const bad of ['<script>alert(1)</script>','<img src=x onerror=alert(1)>','[abrir](javascript:alert%281%29)','<svg onload=alert(1)>','<iframe src="https://evil.example"></iframe>','<a href="data:text/html,evil" onclick="alert(1)">link</a>']){output.innerHTML=w.renderMarkdown(bad);assert.equal(output.querySelectorAll('script,img,svg,iframe,[onclick],[onerror],[onload]').length,0);for(let a of output.querySelectorAll('a'))assert.ok(!/^(javascript|data):/i.test(a.getAttribute('href')||''))}
output.innerHTML=w.renderMarkdown('[Referência](https://example.org/documento)');assert.equal(output.querySelector('a').rel,'noopener noreferrer');assert.equal(output.querySelector('a').target,'_blank');
console.log('Markdown real: títulos, listas, código e tabelas corretos; HTML ativo e URLs perigosas removidos.');dom.window.close();
