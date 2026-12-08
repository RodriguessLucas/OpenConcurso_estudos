/* Aplicar antes do CSS evita um clarão ao abrir com o tema escuro salvo. */
(()=>{const key='oconcurso-theme',root=document.documentElement;let media;try{media=window.matchMedia('(prefers-color-scheme: dark)')}catch{}let saved=null;try{saved=localStorage.getItem(key)}catch{}let explicit=saved==='dark'||saved==='light';
 const moon='<path d="M20.9 13.4A9 9 0 0 1 10.6 3.1 9 9 0 1 0 20.9 13.4Z"/>';
 const sun='<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>';
 function updateButton(){const button=document.getElementById('theme-toggle');if(!button)return;const dark=root.dataset.theme==='dark',label=dark?'Modo claro':'Modo escuro';button.innerHTML=`<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${dark?sun:moon}</svg><span>${label}</span>`;button.title='Ativar '+label.toLowerCase();button.setAttribute('aria-label',button.title);button.setAttribute('aria-pressed',String(dark))}
 function apply(theme){root.dataset.theme=theme;root.style.colorScheme=theme;updateButton()}
 apply(explicit?saved:media?.matches?'dark':'light');
 function bind(){updateButton();const button=document.getElementById('theme-toggle');if(button)button.onclick=()=>{const theme=root.dataset.theme==='dark'?'light':'dark';explicit=true;try{localStorage.setItem(key,theme)}catch{}apply(theme)}}
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',bind,{once:true});else bind();
 media?.addEventListener?.('change',event=>{if(!explicit)apply(event.matches?'dark':'light')});window.addEventListener('storage',event=>{if(event.key!==key)return;explicit=event.newValue==='dark'||event.newValue==='light';apply(explicit?event.newValue:media?.matches?'dark':'light')});
})();
