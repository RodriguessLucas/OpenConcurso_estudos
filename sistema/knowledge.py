"""Busca lexical local: envia somente trechos selecionados, com referência verificável."""
import json,re,unicodedata,hashlib
from pathlib import Path
from html.parser import HTMLParser
STOP=set('a o os as de da do dos das em e um uma que para por com no na ao se como qual explique questao questoes alternativa alternativas sobre'.split())
def terms(text):
 text=''.join(c for c in unicodedata.normalize('NFD',str(text).lower()) if unicodedata.category(c)!='Mn')
 return {t for t in re.findall(r'[a-z0-9]{3,}',text) if t not in STOP}
class TextParser(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.hidden=0
 def handle_starttag(self,t,a):
  if t in ['script','style']:self.hidden+=1
 def handle_endtag(self,t):
  if t in ['script','style']:self.hidden=max(0,self.hidden-1)
 def handle_data(self,d):
  if not self.hidden:self.parts.append(d)
def chunks(text,size=1600):
 for start in range(0,len(text),size-200):yield text[start:start+size]
def search(root,query,limit=5):
 path=root/'seeds/biblioteca.json'
 if not path.exists():return []
 words=terms(query)
 if not words:return []
 matches=[]
 import acervo
 for item in acervo.library(root):
  if item.get('status')!='baixado' or not item.get('path'):continue
  try:source=acervo.resolve(root,item['path'])
  except ValueError:continue
  if source.suffix=='.pdf':file=source.parent/'extraido.txt' if item.get('imported') else root/'conteudos/extraidos'/(source.stem+'.txt')
  else:file=source
  if not file.is_file() or file.suffix not in ['.txt','.html']:continue
  content=file.read_text(errors='replace')[:1000000]
  if file.suffix=='.html':parser=TextParser();parser.feed(content);content=' '.join(parser.parts)
  title_words=terms(item['title'])
  for index,chunk in enumerate(chunks(content)):
   hits=words&terms(chunk)
   if not hits:continue
   score=len(hits)+.5*len(title_words&words)
   page=content[:index*1400].count('\f')+1 if source.suffix=='.pdf' and '\f' in content else None
   matches.append((score,dict(title=item['title'],path=item['path'],url=item.get('url',''),chunk=index+1,page=page,text=chunk)))
 matches.sort(key=lambda x:x[0],reverse=True);result=[];per_file={}
 for score,row in matches:
  if per_file.get(row['path'],0)>=2:continue
  row['reference']='R'+str(len(result)+1);result.append(row);per_file[row['path']]=per_file.get(row['path'],0)+1
  if len(result)>=limit:break
 return result

def weaknesses(data):
 lookup={q['id']:q for q in data['questions']};topics={t['id']:t['title'] for t in data['topics']};counts={}
 for attempt in data.get('attempts',[])[-150:]:
  if attempt.get('correct') and not attempt.get('guessed'):continue
  q=lookup.get(attempt.get('question'))
  if not q:continue
  tid=q.get('topicOverride',q['topic']);counts[tid]=counts.get(tid,0)+1
 return [dict(topic=tid,title=topics.get(tid,tid),mistakes=n) for tid,n in sorted(counts.items(),key=lambda x:x[1],reverse=True)[:5]]
