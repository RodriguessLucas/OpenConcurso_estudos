const vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert/strict');
const context={render(){},sourceBlock(){},bindBank(){},window:{addEventListener(){}},document:{addEventListener(){}},state:{topics:[{id:'t',group:'TI',status:'concluido'}],questions:[{id:'q',topic:'t'}],attempts:[{question:'q',date:'2026-12-08',correct:false,elapsedSeconds:60},{question:'q',date:'2026-12-08',correct:true,elapsedSeconds:30}],sessions:[{date:'2026-12-08',minutes:45}],reviews:[{done:true,completed:'2026-12-08'}],exams:[]},subject:()=> 'TI',day:d=>d?d.toISOString().slice(0,10):'2026-12-08'};
vm.createContext(context);vm.runInContext(fs.readFileSync(__dirname+'/../sistema/features.js','utf8'),context);
let report=vm.runInContext('reportData()',context);assert.equal(report.correct,1);assert.equal(report.seconds,90);assert.equal(report.groups.TI.n,2);assert.equal(report.sessions[0].minutes,45);
vm.runInContext("reportStart='2026-12-09'",context);assert.equal(vm.runInContext('reportData().attempts.length',context),0);
assert.throws(()=>vm.runInContext('validateGenerated([{prompt:"Questão incompleta"}])',context));
vm.runInContext('validateGenerated([{prompt:"Uma questão de teste",options:{A:"a",B:"b",C:"c",D:"d",E:"e"},answer:"A",explanation:"Explicação",difficulty:"Média",rationale:{A:"a",B:"b",C:"c",D:"d",E:"e"}}])',context);
console.log('Relatórios: métricas e datas corretas; importação de IA validada.');
