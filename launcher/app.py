#!/usr/bin/env python3
"""Janela do oConcurso. Ao sair, encerra o Compose sem remover dados."""
import sys,os,threading,signal,fcntl
from pathlib import Path
from lifecycle import DockerLifecycle,ROOT,URL
from zoom import clamp_zoom,load_zoom,save_zoom

def prerequisites():
 import gi
 gi.require_version('Gtk','3.0');gi.require_version('WebKit2','4.1')
 from gi.repository import Gtk,WebKit2,GLib,GdkPixbuf
 return Gtk,WebKit2,GLib,GdkPixbuf

def main():
 Gtk,WebKit2,GLib,GdkPixbuf=prerequisites()
 # Um processo por projeto evita que duas janelas disputem o mesmo Compose.
 (ROOT/'dados').mkdir(exist_ok=True)
 lock=(ROOT/'dados/launcher.lock').open('w')
 try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 except BlockingIOError:
  dialog=Gtk.MessageDialog(message_type=Gtk.MessageType.INFO,buttons=Gtk.ButtonsType.OK,text='O oConcurso já está aberto.');dialog.format_secondary_text('Use a janela existente para estudar ou sair.');dialog.run();dialog.destroy();return 0
 controller=DockerLifecycle();closing=False;ready=False
 window=Gtk.Window(title='oConcurso · Estudos de TI');window.set_default_size(1280,850)
 window.set_icon_from_file(str(ROOT/'launcher/icone.svg'))
 layout=Gtk.Box(orientation=Gtk.Orientation.VERTICAL);window.add(layout)
 bar=Gtk.Box(spacing=14);bar.set_border_width(10);layout.pack_start(bar,False,False,0)
 status=Gtk.Label(label='Iniciando o sistema no Docker…');status.set_xalign(0);bar.pack_start(status,True,True,0)
 quit_button=Gtk.Button(label='Sair');bar.pack_end(quit_button,False,False,0)
 stack=Gtk.Stack();layout.pack_start(stack,True,True,0)
 wait=Gtk.Label(label='oConcurso\n\nAguarde enquanto o sistema é preparado.');stack.add_named(wait,'wait')
 web=WebKit2.WebView();stack.add_named(web,'web')
 from gi.repository import Gdk
 zoom_path=ROOT/'dados/interface.json'
 zoom_controls=Gtk.Box(spacing=4)
 zoom_out=Gtk.Button(label='−');zoom_reset=Gtk.Button(label='100%');zoom_in=Gtk.Button(label='+')
 for button,label in [(zoom_out,'Diminuir zoom (Ctrl + −)'),(zoom_reset,'Restaurar zoom (Ctrl + 0)'),(zoom_in,'Aumentar zoom (Ctrl + +)')]:
  button.set_tooltip_text(label);button.get_accessible().set_name(label);zoom_controls.pack_start(button,False,False,0)
 bar.pack_start(zoom_controls,False,False,0)
 status.set_ellipsize(3)
 def set_zoom(value):
  value=clamp_zoom(value);web.set_zoom_level(value);zoom_reset.set_label(f'{round(value*100)}%');zoom_out.set_sensitive(value>.5);zoom_in.set_sensitive(value<2)
  try:save_zoom(zoom_path,value)
  except OSError:pass
 set_zoom(load_zoom(zoom_path))
 zoom_out.connect('clicked',lambda *_:set_zoom(web.get_zoom_level()-.1))
 zoom_in.connect('clicked',lambda *_:set_zoom(web.get_zoom_level()+.1))
 zoom_reset.connect('clicked',lambda *_:set_zoom(1))
 def zoom_key(window,event):
  if not event.state&Gdk.ModifierType.CONTROL_MASK:return False
  key=Gdk.keyval_name(event.keyval)
  if key in ['plus','equal','KP_Add']:set_zoom(web.get_zoom_level()+.1)
  elif key in ['minus','KP_Subtract']:set_zoom(web.get_zoom_level()-.1)
  elif key in ['0','KP_0']:set_zoom(1)
  else:return False
  return True
 window.connect('key-press-event',zoom_key)
 def zoom_scroll(view,event):
  if not event.state&Gdk.ModifierType.CONTROL_MASK:return False
  if event.direction==Gdk.ScrollDirection.UP:set_zoom(web.get_zoom_level()+.1)
  elif event.direction==Gdk.ScrollDirection.DOWN:set_zoom(web.get_zoom_level()-.1)
  elif event.direction==Gdk.ScrollDirection.SMOOTH:
   valid,dx,dy=event.get_scroll_deltas()
   if valid and dy:set_zoom(web.get_zoom_level()+(.1 if dy<0 else -.1))
  return True
 web.connect('scroll-event',zoom_scroll)

 # Links de provas/PDFs abrem no navegador do PC. A janela principal mantém o ciclo de vida.
 def policy(view,decision,kind):
  if kind==WebKit2.PolicyDecisionType.NEW_WINDOW_ACTION:
   import webbrowser
   uri=decision.get_navigation_action().get_request().get_uri()
   if uri.startswith(('http://','https://')):webbrowser.open(uri)
   decision.ignore();return True
  return False
 web.connect('decide-policy',policy)
 def download_started(context,download):
  from urllib.parse import unquote
  import re
  def destination(item,name):
   folder=Path(GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_DOWNLOAD) or str(Path.home()/'Downloads'));folder.mkdir(exist_ok=True)
   safe=Path(name).name or 'oconcurso-backup.json';target=folder/safe;n=1
   while target.exists():target=folder/(Path(safe).stem+f'-{n}'+Path(safe).suffix);n+=1
   item.set_destination(target.as_uri());return True
  download.connect('decide-destination',destination)
 web.get_context().connect('download-started',download_started)
 def message(text,error=False):
  status.set_text(text)
  if error:
   stack.set_visible_child_name('wait');wait.set_text(text+'\n\nDetalhes em dados/launcher.log.\nUse Sair para encerrar ou tentar novamente.');quit_button.set_label('Tentar encerrar novamente' if closing else 'Sair')
 def stopped(error=None):
  if error:message('Não foi possível encerrar o Docker: '+str(error),True);quit_button.set_sensitive(True)
  else:Gtk.main_quit()
 def stop_worker():
  try:controller.stop();GLib.idle_add(stopped)
  except Exception as e:GLib.idle_add(stopped,str(e))
 def request_close(*args):
  nonlocal closing
  if closing and not quit_button.get_sensitive():return True
  closing=True;quit_button.set_sensitive(False);status.set_text('Encerrando o Docker e preservando seus dados…');web.set_sensitive(False)
  # Durante a partida, o mesmo worker conclui o up antes do down.
  if ready:threading.Thread(target=stop_worker,daemon=True).start()
  return True
 def started(error=None):
  nonlocal ready
  ready=True
  if closing:threading.Thread(target=stop_worker,daemon=True).start();return
  if error:message('Falha ao iniciar: '+str(error),True)
  else:status.set_text('oConcurso · Ao fechar esta janela, o Docker será encerrado.');stack.set_visible_child_name('web');web.load_uri(URL)
 def start_worker():
  try:controller.start();GLib.idle_add(started)
  except Exception as e:GLib.idle_add(started,str(e))
 window.connect('delete-event',request_close);quit_button.connect('clicked',request_close)
 for sig in [signal.SIGTERM,signal.SIGINT]:GLib.unix_signal_add(GLib.PRIORITY_DEFAULT,sig,request_close)
 window.show_all();stack.set_visible_child_name('wait');threading.Thread(target=start_worker,daemon=True).start();Gtk.main()
 lock.close();return 0
if __name__=='__main__':
 if '--check' in sys.argv:
  prerequisites();print('GTK 3 e WebKit 4.1 disponíveis.');sys.exit(0)
 sys.exit(main())
