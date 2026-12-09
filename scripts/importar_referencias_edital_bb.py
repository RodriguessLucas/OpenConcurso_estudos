"""Gera somente catálogo de links atribuído; não copia livros, cursos ou questões."""
import re,json,hashlib,urllib.parse,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def parse(text,commit=None):
 rows=[];seen=set();category='Geral'
 for line in text.splitlines():
  if re.fullmatch(r'\*\*[^*]+\*\*',line.strip()):category=line.strip().strip('*')
  for title,url in re.findall(r'\[([^\]]+)\]\((https?://[^)]+)\)',line):
   parsed=urllib.parse.urlsplit(url)
   if parsed.hostname in ['www.youtube.com','youtube.com'] and parsed.path=='/redirect':url=urllib.parse.parse_qs(parsed.query).get('q',[url])[0];parsed=urllib.parse.urlsplit(url)
   if parsed.scheme not in ['http','https'] or not parsed.hostname or parsed.username or parsed.password or url in seen:continue
   seen.add(url);commercial=parsed.hostname in ['amzn.to','amazon.com.br','www.amazon.com.br'];kind='livro comercial' if commercial else 'vídeo/playlist' if parsed.hostname in ['youtu.be','youtube.com','www.youtube.com'] else 'PDF externo' if parsed.path.lower().endswith('.pdf') else 'site/curso/documentação'
   title=title.replace('**','').strip()
   if title.startswith('http'):title=category+' · '+parsed.hostname
   rows.append(dict(id='bb-ref-'+hashlib.sha256(url.encode()).hexdigest()[:12],title=title,category=category,url=url,kind=kind,commercial=commercial,source='https://github.com/programacaodinamica/edital-bb',sourceCommit=commit,availability='link de referência; disponibilidade não verificada',context='Curadoria BB Agente de Tecnologia 2022/2023; não é edital atual do BNB nem banco de questões'))
 return rows
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('readme',type=Path);parser.add_argument('--commit',help='Commit de origem conferido; sem valor, a revisão fica não identificada.');args=parser.parse_args();rows=parse(args.readme.read_text(),args.commit);(ROOT/'seeds/referencias_externas.json').write_text(json.dumps(dict(source='https://github.com/programacaodinamica/edital-bb',sourceCommit=args.commit,licenseNote='Repositório sem LICENSE identificado; catálogo de links atribuído, sem republicar os materiais externos.',items=rows),ensure_ascii=False,indent=2)+'\n');print(len(rows),'links de referência catalogados; nenhum arquivo de questões ou banco SQL no repositório de origem.')
