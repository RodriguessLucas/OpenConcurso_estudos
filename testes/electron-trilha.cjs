const {app,BrowserWindow}=require('electron');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
app.whenReady().then(async()=>{
 const win=new BrowserWindow({show:false,webPreferences:{sandbox:true,contextIsolation:true}});
 await win.loadURL('http://127.0.0.1:8765');
 assert(await win.webContents.executeJavaScript("!!document.querySelector('[data-tab=trail]')"));
 await win.loadURL('about:blank');
 await win.webContents.executeJavaScript(`
 document.body.innerHTML='<main id="view"><details class="bnb-week"><section id="ciclo-dia-0"></section><section id="ciclo-dia-1"></section></details></main>';
 var state={questions:[],attempts:[],reviews:[{id:'r',topic:'t',due:'2026-12-01',done:false}]},tab='trail',busy=false;
 var day=()=> '2026-12-01',after=day,cycleStart=day,cycleDate=(_,i)=>'2026-12-0'+(1+i),topic=()=>'Português',esc=String,change=async fn=>fn();
 `);
 await win.webContents.executeJavaScript(fs.readFileSync(path.join(__dirname,'../sistema/progress-panel.js'),'utf8'));
 const due=await win.webContents.executeJavaScript(`
 const source=document.querySelector('[draggable="true"]'), dest=document.querySelector('[data-review-day="2026-12-02"]');
 const transfer=new DataTransfer();
 for(const [name,el] of [['dragstart',source],['dragover',dest],['drop',dest]])el.dispatchEvent(new DragEvent(name,{bubbles:true,cancelable:true,dataTransfer:transfer}));
 state.reviews[0].due`);
 assert.equal(due,'2026-12-02');console.log('Electron: interface local aberta e revisão reagendada pelo drop.');app.exit(0);
}).catch(err=>{console.error(err);app.exit(1)});
