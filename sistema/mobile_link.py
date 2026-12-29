"""Controle local dos dois contêineres de acesso temporário."""
import datetime, json, re, subprocess, threading, time
from pathlib import Path

LOCK=threading.Lock()
ROOT=Path(__file__).resolve().parents[1]
def docker(*args):
    try:
        p=subprocess.run(['docker',*args],capture_output=True,timeout=18,
                         creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    except (OSError,subprocess.TimeoutExpired):
        raise ValueError('Abra o Docker Desktop no computador e tente novamente.') from None
    if p.returncode:
        raise ValueError('Confira o Docker Desktop e os contêineres bnb-auth e bnb-link.')
    return (p.stdout+p.stderr).decode('utf8','replace').strip()

def inspect_pair():
    a,b=json.loads(docker('inspect','bnb-auth','bnb-link'))
    if (b['HostConfig']['NetworkMode']!='container:'+a['Id'] or
        b['Config']['Cmd']!=['tunnel','--no-autoupdate','--url','http://127.0.0.1:9876'] or
        a['Config']['Cmd']!=['python','/proxy.py'] or
        '/tmp' not in (a['HostConfig']['Tmpfs'] or {}) or
        not any(m['Destination']=='/proxy.py' and Path(m['Source'])==ROOT/'dados/mobile_proxy.py' for m in a['Mounts'])):
        raise ValueError('Configuração do acesso móvel diferente da esperada.')
    return a['State'],b['State']

def close():
    docker('stop','-t','2','bnb-auth','bnb-link')

def url_for(link):
    logs=docker('logs','--since',link['StartedAt'],'--tail','100','bnb-link')
    return next(iter(re.findall(r'https://[a-z0-9-]+\.trycloudflare\.com\b',logs)),'')

def control(action):
    with LOCK:
        if action=='stop':
            close()
            return {'active':False}
        auth,link=inspect_pair()
        if action=='start' and not (auth['Running'] and link['Running']):
            if link['Running'] or auth['Running']:close()
            try:
                docker('start','bnb-auth')
                for _ in range(10):
                    try:
                        docker('exec','bnb-auth','test','-s','/tmp/pass')
                        break
                    except ValueError:time.sleep(.4)
                else:raise ValueError('A senha temporária não ficou pronta.')
                docker('start','bnb-link')
                auth,link=inspect_pair()
                for _ in range(25):
                    url=url_for(link)
                    if url:break
                    time.sleep(1)
                else:raise ValueError('A Cloudflare não forneceu um link. Tente novamente.')
                docker('exec','bnb-auth','python','-c',"import pathlib,sys;pathlib.Path('/tmp/host').write_text(sys.argv[1])",url[8:])
            except Exception:
                close()
                raise
        if not (auth['Running'] and link['Running']):
            return {'active':False,'partial':auth['Running'] or link['Running']}
        url=url_for(link)
        expires=datetime.datetime.fromisoformat(auth['StartedAt'].replace('Z','+00:00'))+datetime.timedelta(hours=12)
        result=dict(active=True,url=url,username='lucas',expires=expires.isoformat())
        if action=='reveal':result['password']=docker('exec','bnb-auth','cat','/tmp/pass')
        return result

def handle(handler):
    host=handler.headers.get('Host','')
    if (handler.client_address[0]!='127.0.0.1' or
        host not in ('127.0.0.1:8765','localhost:8765') or
        handler.headers.get('Origin')!='http://'+host or
        handler.headers.get('X-Local-Settings')!='1'):
        return handler.response({'error':'Apenas no computador local.'},403)
    try:
        size=int(handler.headers.get('Content-Length','0'))
        if not 0<size<100:raise ValueError('Pedido inválido.')
        action=handler.rfile.read(size).decode()
        if action not in ('status','start','stop','reveal'):raise ValueError('Ação inválida.')
        return handler.response(control(action))
    except ValueError as e:return handler.response({'error':str(e)},400)
