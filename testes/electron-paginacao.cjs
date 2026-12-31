const {app,BrowserWindow}=require('electron');
const assert=require('node:assert/strict');
app.whenReady().then(async()=>{
 const win=new BrowserWindow({show:false,webPreferences:{sandbox:true,contextIsolation:true}});
 await win.loadURL('http://127.0.0.1:8765');
 const run=code=>win.webContents.executeJavaScript(code);
 for(let i=0;i<120&&!await run("Boolean(typeof state!=='undefined' && state?.questions && library?.length)");i++) await new Promise(resolve=>setTimeout(resolve,250));
 await run("document.querySelector('[data-tab=library]').click()");
 const snapshot=()=>run("({titles:[...document.querySelectorAll('.study-topic-grid article h3')].map(el=>el.textContent),page:document.querySelector('[data-list-page=library]')?.parentElement.textContent})");
 const first=await snapshot();assert.equal(first.titles.length,20);
 await run("document.querySelector('[data-list-page=library][data-step=\"1\"]').click()");
 const second=await snapshot();assert.match(second.page,/Página 2/);assert.notDeepEqual(first.titles,second.titles);
 await run("const select=document.querySelector('#filter');select.value='pdf';select.dispatchEvent(new Event('change',{bubbles:true}))");
 const filtered=await snapshot();assert.ok(filtered.titles.length>0&&filtered.titles.length<=20);if(filtered.page)assert.match(filtered.page,/Página 1/);
 assert(await run("[...document.querySelectorAll('.study-topic-grid article')].every(el=>el.querySelector('.badge').textContent.toLowerCase()==='pdf')"));
 console.log('Biblioteca real no Electron: avançou à página 2 e voltou à primeira ao filtrar PDFs.');app.exit(0)
}).catch(e=>{console.error(e);app.exit(1)});
