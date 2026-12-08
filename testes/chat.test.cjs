const vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert/strict');
const button={setAttribute(){}};
const context={localStorage:{getItem(){return null},setItem(){}},document:{createElement(){return button},body:{append(){}}}};
vm.createContext(context);vm.runInContext(fs.readFileSync('sistema/chat.js','utf8'),context);
assert.equal(vm.runInContext('chatHistory([null,{role:"system",content:"Não transmitir"},{role:"user",content:"Dúvida"},{role:"assistant",content:"Resposta"}]).length',context),2);
assert.equal(vm.runInContext('chatHistory(Array.from({length:20},()=>({role:"user",content:"x"}))).length',context),12);
assert.equal(vm.runInContext('chatHistory([{role:"assistant",content:"x".repeat(15000)}])[0].content.length',context),12000);
console.log('Histórico do chat limitado, papéis filtrados e mensagens truncadas corretamente.');
