const fs=require('fs'),assert=require('assert/strict'),{JSDOM}=require('jsdom')
const w=new JSDOM('<article><button data-check="q"></button></article>',{runScripts:'outside-only'}).window
const source=fs.readFileSync('sistema/bank.js','utf8')
const handler=source.slice(source.indexOf("document.querySelectorAll('[data-check]').forEach"),source.indexOf('\n});',source.indexOf("document.querySelectorAll('[data-check]').forEach"))+4)
w.eval(`var state={questions:[{id:'q',answer:'A'}],attempts:[],topics:[],reviews:[]}, revision=1,busy=false,bankSelections={q:'A'},bankFeedback={}; var bankResponse=()=>state.attempts.at(-1),id=()=>'new',day=()=>'2026-12-30',render=()=>{},api=async(url)=>{if(url==='/api/state')return {revision:2,data:{questions:[{id:'q',answer:'A'}],attempts:[],topics:[],reviews:[]}};if(++calls===1)throw Object.assign(Error(),{status:409});return {revision:3,correct:true}};var calls=0,structuredClone=obj=>JSON.parse(JSON.stringify(obj)); function bnbBatchAnswer(q,a){a.bnbBatch='diario';return true}`)
w.eval(handler);(async()=>{await w.document.querySelector('button').onclick();assert.equal(w.eval('state.attempts.length'),1);assert.equal(w.eval('state.attempts[0].bnbBatch'),'diario');assert.equal(w.eval('state.attempts[0].correct'),true);console.log('OK: conflito de revisão e registro único no lote diário')})().catch(e=>{console.error(e);process.exitCode=1})

