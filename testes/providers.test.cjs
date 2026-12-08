const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');
let source=fs.readFileSync('sistema/providers.js','utf8')+'\n'+fs.readFileSync('sistema/oauth.js','utf8')+'\n'+fs.readFileSync('sistema/model-guide.js','utf8');
let context={aiConfig:{connections:[]},esc:x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;')};vm.createContext(context);vm.runInContext(source,context);
let html=vm.runInContext('connectionsView({connections:[],googleOAuthConfigured:false})',context);for(let name of ['Continuar com ChatGPT','Entrar com Google','Entrar com OpenRouter','NVIDIA','Quais modelos usar?'])assert.ok(html.includes(name));
let groups=vm.runInContext('MODEL_GUIDE.map(m=>m.group)',context);for(let group of ['free','paid','local'])assert.ok(groups.includes(group));
let models=vm.runInContext('MODEL_GUIDE',context);assert.equal(new Set(models.map(m=>m.model)).size,models.length);for(let model of models)assert.ok(model.source.startsWith('https://'));
let unsafe=vm.runInContext('connectionsView({connections:[{id:"one",name:"<script>fake</script>",account:"<b>fake</b>",models:["<model>"],enabled:true,authType:"oauth"}]})',context);assert.ok(!unsafe.includes('<script>fake'));assert.ok(unsafe.includes('Login autorizado'));assert.ok(unsafe.includes('Entrar novamente'));
console.log('Provedores: botões de login, catálogo de sugestões e escape de contas verificados.');
