'use strict'
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const ctx={document:{addEventListener(){}},shuffleQuestionRows:a=>a.slice(),localStorage:{getItem:()=>null,setItem(){}},day:()=> '2027-01-01',after:n=>'2027-01-'+String(n+1).padStart(2,'0'),id:()=>String(++serial),state:{reviews:[],attempts:[],questions:[]},bankFilters:{},assert,console}
let serial=0
const src=['cycle-bnb','bnb'].map(f=>fs.readFileSync(__dirname+'/../sistema/'+f+'.js','utf8')).join('\n')
vm.runInNewContext(src+`
const make=(i,n=4)=>({id:'x'+i,topic:'t'+n,board:'FGV',printSeries:'BNB TI · Edição 7',difficulty:bnbGrades[i%3],trainingLevel:bnbScales[Math.floor(i/3)%3]})
const questions=Array.from({length:45},(_,i)=>make(i))
state.questions=[...questions,{...make(51),official:true},{...make(52),annulled:true},{...make(53),printSeries:'BNB TI · Edição 6'}]
const stats=()=>bnbPracticeIndex(state).topics.get(4)
assert.equal(stats().rows.length,45)
assert.equal(stats().step,0)
for(let i=0;i<5;i++)state.attempts.push({question:'x0',correct:true})
assert.equal(stats().block.size,1)
for(let i=1;i<5;i++)state.attempts.push({question:'x'+i,correct:true,guessed:i===4})
assert.equal(stats().step,1)
for(let i=5;i<10;i++)state.attempts.push({question:'x'+i,correct:true,guessed:i<7})
assert.equal(stats().step,1)
for(let i=10;i<15;i++)state.attempts.push({question:'x'+i,correct:true,confidence:'low'})
assert.equal(stats().step,0)
const idx=bnbPracticeIndex(state)
assert(bnbPick(idx,[4],2,'review',7).every(k=>!bnbSafe(stats().latest.get(k))))
assert(bnbPick(idx,[4],2,'review',21).every(k=>!stats().latest.has(k)))
assert.equal(new Set(bnbPick(idx,[4],20,'lesson')).size,20)
for(let i=0;i<50;i++)state.attempts.push({question:'x'+i%45,correct:true})
assert.equal(stats().step,8)
bankFilters={ids:['x1','x2'],cycleBatch:{id:'a',mode:'lesson'}}
const reply=i=>{const a={question:'x'+i,correct:true,date:day()};state.attempts.push(a);bnbBatchAnswer(questions[i],a)}
reply(1);reply(2);bnbPlanReviews('t4')
assert.deepEqual(state.reviews.map(x=>x.due).join(','),'2027-01-02,2027-01-08,2027-01-22')
state.reviews[0].due=day()
bankFilters.cycleBatch={id:'b',mode:'review',review:state.reviews[0].id}
reply(1);reply(1)
assert(!state.reviews[0].done)
reply(2)
assert(state.reviews[0].done&&!state.reviews[1].done)
const html=cycleSchedule({start:'2027-01-04',line:i=>String(i),book:s=>s,topicName:n=>String(n),done:{},practice:bnbCalendarAction})
assert.equal((html.match(/class="cycle-day"/g)||[]).length,63)
assert.equal((html.match(/class="cycle-review"/g)||[]).length,135)
assert.equal((html.match(/data-cycle-week/g)||[]).length,9)
assert.equal(new Set(cycleWeeks.flat()).size,47)
console.log('OK · progressão, chutes, revisão espaçada, 47 tópicos e treino semanal')
`,ctx)
