"""Gateway do BNB Auth. Executado apenas no contêiner, sem acesso ao Docker."""
import base64, http.client, json, os, re, secrets, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

POST = {
    '/api/attempts': None, '/api/state': None, '/api/exams': None,
    '/api/catalog': 'list overview dashboard summary detail chat-list chat-new chat-get chat-save chat-update'.split(),
    '/api/concursos': ['list','get'],
    '/api/trail': 'dashboard preview apply add-task complete diagnose confirm-diagnosis link-video search-videos'.split(),
    '/api/ai': 'assistant ask explain generate classify study-resources'.split(),
}
GET = {'/api/state','/api/health','/api/library','/api/ai/config'}
def allowed(method, path, body):
    if method=='POST':
        if path not in POST or not isinstance(body,dict):return False
        return POST[path] is None or body.get('action') in POST[path]
    if path in GET or path=='/':return True
    name=unquote(path)
    if '..' in name or '\\' in name or '//' in name:return False
    return bool(re.fullmatch(r'/(vendor/)?[\w.-]+\.(js|css|png|jpg|webp)|/(materiais|acervo)/[^?#]+\.(pdf|png|jpg|webp|md|txt)',name,re.I))

class Proxy(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_GET(self):
        host=self.headers.get('Host','')
        if not Path('/tmp/host').exists() or host!=Path('/tmp/host').read_text().strip():
            return self.send_error(403)
        if not secrets.compare_digest(self.headers.get('Authorization','').encode(),self.server.token):
            self.send_response(401)
            self.send_header('WWW-Authenticate','Basic realm="OpenConcursos"')
            self.send_header('Cache-Control','no-store')
            self.end_headers()
            return
        path=self.path.split('?')[0]
        if self.command=='POST' and self.headers.get('Origin')!='https://'+host:return self.send_error(403)
        if self.headers.get('Transfer-Encoding'):return self.send_error(400)
        try:
            size=int(self.headers.get('Content-Length',0))
            if not 0<=size<=(32_000_000 if path=='/api/state' else 10_000_000):return self.send_error(413)
            raw=self.rfile.read(size)
            body=json.loads(raw) if self.command=='POST' else None
        except ValueError:return self.send_error(400)
        if not allowed(self.command,path,body):return self.send_error(403)
        headers={'Content-Type':'application/json','Origin':'http://127.0.0.1:8765'}
        if self.headers.get('Range'):headers['Range']=self.headers['Range']
        c=http.client.HTTPConnection('host.docker.internal',8765,timeout=100)
        try:
            c.request(self.command,self.path,raw,headers)
            r=c.getresponse()
            self.send_response(r.status)
            for k in ['Content-Type','Content-Length','Content-Range','Accept-Ranges','Content-Disposition']:
                if r.getheader(k):self.send_header(k,r.getheader(k))
            self.send_header('Cache-Control','no-store')
            self.send_header('Referrer-Policy','no-referrer')
            self.send_header('X-Frame-Options','SAMEORIGIN')
            self.send_header('X-Content-Type-Options','nosniff')
            self.end_headers()
            while chunk:=r.read(65536):self.wfile.write(chunk)
        except (OSError,http.client.HTTPException):self.close_connection=True
        finally:c.close()
    do_POST=do_HEAD=do_GET

if __name__=='__main__':
    os.umask(0o077)
    server=ThreadingHTTPServer(('127.0.0.1',9876),Proxy)
    password=secrets.token_urlsafe(16)
    server.token=b'Basic '+base64.b64encode(('lucas:'+password).encode())
    Path('/tmp/pass').write_text(password)
    server.timeout=2
    limit=time.monotonic()+43200
    while time.monotonic()<limit:server.handle_request()
