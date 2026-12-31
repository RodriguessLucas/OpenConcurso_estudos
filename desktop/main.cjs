const {app,BrowserWindow,dialog,shell}=require('electron');
const {execFile}=require('node:child_process');
const {promisify}=require('node:util');
const path=require('node:path');
const run=promisify(execFile);
const origin='http://127.0.0.1:8765';
let window;
async function open(){
 await run('docker',['compose','up','-d','--wait'],{cwd:path.join(__dirname,'..'),windowsHide:true,timeout:120000});
 window=new BrowserWindow({width:1280,height:850,webPreferences:{contextIsolation:true,sandbox:true,nodeIntegration:false}});
 window.webContents.setWindowOpenHandler(({url})=>{const dest=new URL(url);if(['https:','http:'].includes(dest.protocol))shell.openExternal(url);return {action:'deny'}});
 window.webContents.on('will-navigate',(event,url)=>{if(new URL(url).origin!==origin)event.preventDefault()});
 await window.loadURL(origin);
}
if(!app.requestSingleInstanceLock())app.quit();
else{
 app.on('second-instance',()=>window?.focus());
 app.whenReady().then(open).catch(err=>{dialog.showErrorBox('Falha ao iniciar o oConcurso',err.message);app.quit()});
 app.on('window-all-closed',()=>app.quit());
}
