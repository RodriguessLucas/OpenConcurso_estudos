"""Controle do Docker separado da janela para permitir testes sem interface."""
import subprocess,time,urllib.request,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
URL='http://127.0.0.1:8765'
class DockerLifecycle:
 def __init__(self,root=ROOT):self.root=root;self.log=root/'dados'/'launcher.log'
 def compose(self,*args):
  self.log.parent.mkdir(exist_ok=True)
  with self.log.open('a') as output:
   subprocess.run(['docker','compose','--project-name','oconcurso','--project-directory',str(self.root),'-f',str(self.root/'compose.yaml'),*args],cwd=self.root,stdout=output,stderr=subprocess.STDOUT,check=True,timeout=300)
 def start(self):
  try:self.compose('up','-d','--no-build')
  except subprocess.CalledProcessError:self.compose('up','-d','--build')
  deadline=time.monotonic()+60
  while time.monotonic()<deadline:
   try:
    with urllib.request.urlopen(URL+'/api/health',timeout=2) as r:
     if json.load(r).get('ok'):return
   except (OSError,ValueError):pass
   time.sleep(.5)
  raise RuntimeError('O sistema não respondeu após iniciar o Docker.')
 def stop(self):self.compose('down','--timeout','15')
