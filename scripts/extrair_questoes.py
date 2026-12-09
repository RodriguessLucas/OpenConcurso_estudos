"""Extração auditável de provas públicas. Guarda texto completo e liga cada item ao PDF/página."""
import re,json,subprocess,hashlib,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];LIB=json.loads((ROOT/'seeds/biblioteca.json').read_text());OUT=ROOT/'conteudos/extraidos';OUT.mkdir(parents=True,exist_ok=True)
TOPICS=json.loads((ROOT/'seeds/conteudos.json').read_text())
def find(fragment):return next(x for x in LIB if fragment in x.get('path',''))
def text(item,layout=False):
 path=ROOT/item['path'];output=OUT/(path.stem+('-layout' if layout else '')+'.txt')
 result=subprocess.check_output(['pdftotext','-layout' if layout else '-raw',str(path),'-']).decode('utf8','replace');output.write_text(result);return result
# Preservar extração integral de todos os PDFs, inclusive gabaritos e discursivas.
for item in LIB:
 if item.get('format')=='pdf' and item['status']=='baixado':text(item);text(item,True)
def ce_answers(item):
 s=text(item,True);answers={};nums=[]
 for line in s.splitlines():
  if line.strip().startswith('Item'):nums=[int(x) for x in re.findall(r'\d+',line)]
  elif line.strip().startswith('Gabarito'):answers.update(zip(nums,re.findall(r'\b[CEX]\b',line)))
 return {n:('Certo' if a=='C' else 'Errado' if a=='E' else 'Anulada') for n,a in answers.items() if n}
def multi_answers(item,page,index=None,block=None):
 s=text(item,True).split('\f')[page-1]
 if block:
  s=s.split(block,1)[1];s=re.split(r'BLOCO\s+\d+\s*[–-]',s)[0]
 answers={}
 for line in s.splitlines():
  pairs=re.findall(r'(\d{1,3})\s*-\s*(Anulada|[ABCDE]|\*)\b',line,re.I)
  selected=pairs if index is None else pairs[index:index+1]
  for n,a in selected:answers[int(n)]='Anulada' if a.lower()=='anulada' or a=='*' else a.upper()
 return answers
rules=[
 ('Criptografia:',r'criptograf|certifica[çc]|assinatura digital|\bTLS\b'),('Autenticação e Autorização',r'oauth|openid|open id|jwt|autentica|autoriza|controle de acesso'),('Segurança no desenvolvimento',r'owasp|seguran[çc]|vulnerab|iso/iec|confidencial|integridade|firewall|malware'),
 ('SQL (ANSI)',r'\bsql\b|select |\bjoin\b|[íi]ndice|\bddl\b|\bdml\b'),('Gerenciamento de transações',r'transa[çc]|isolamento|\bacid\b|bloqueio'),('Projeto relacional',r'normaliza|forma normal|chave prim|chave estrangeira|relacional'),('Bancos NoSQL',r'nosql|valor.chave|chave.valor|mongodb|\bcap\b'),('Conceitos de Data Warehouse',r'data warehouse|data lake|big data|ci[eê]ncia de dados|learning|hadoop|llm|neura|bayes|cluster'),
 ('Metodologias ágeis',r'scrum|kanban|\bxp\b|sprint|[áa]gil|agile'),('Testes de software',r'teste|\btdd\b|\bbdd\b'),('Engenharia de requisitos',r'requisito|prot[óo]tipo|hist[óo]ria de usu'),('Métricas e estimativas',r'pontos de fun|ifpug|estimativa'),('Cultura e práticas',r'devops|cont[íi]nua|versiona|\bgit\b|puppet|pipeline'),
 ('Contêineres',r'cont[eê]iner|container|docker|kubernetes'),('Modelos de serviço em nuvem',r'nuvem|cloud|iaas|paas|saas|elasticidade'),('Estilos arquiteturais',r'arquitetura|microsservi|\bmvc\b|evento'),('Integração e APIs',r'\bhttp\b|\brest\b|\bapi\b|json|xml|soap|grpc'),('Princípios SOLID',r'solid|padr[ãõ]o de projeto|design pattern'),('Java (',r'\bjava\b|spring'),('JavaScript / TypeScript',r'javascript|typescript|html|css|angular|react|front.end'),('Python (',r'python'),('Sistemas Operacionais',r'thread|processo|mem[óo]ria|escalonamento|linux|sistema operacional'),('Redes de Computadores',r'\btcp\b|\bip\b|\bosi\b|rotea|protocolo|\bdns\b'),('Estruturas de controle',r'algoritmo|complexidade|recurs|bubble|fila|pilha|hash|vari[áa]vel|constante|ordena'),('Governança de TI',r'itil|cobit|governan|gest[ãa]o de servi')]
def classify(s):
 for part,pattern in rules:
  if re.search(pattern,s,re.I):
   t=next((t for t in TOPICS if part.lower() in t['title'].lower()),None)
   if t:return t['id']
 return next(t['id'] for t in TOPICS if 'Linguagens,' in t['group'])
def clean(s):
 s=s.replace('\nR\nA\nSC\nU\nN\nH\nO','')
 s=re.sub(r'\n(?:- TECNOLOGIA DA INFORMAÇÃO\n)?\d{1,2}\n(?:CAIXAECONÔMICAFEDERAL|GABARITO 1)','\n',s)
 s=re.sub(r'(?m)^(?:CAIXAECONÔMICAFEDERAL|- TECNOLOGIA DA INFORMAÇÃO|GABARITO 1)\s*$','',s)
 s=re.sub(r'\d*\s*CEBRASPE – (?:BNB|BCB|SERPRO) – Edital: \d{4}','',s)
 s=re.sub(r'\bPROVA \d+[^\n]*\n','',s);return s.strip()
def extract(item,first,last,answers,meta,ce=False):
 raw=text(item);starts={};pos=0
 # Buscar numeração sequencial no corpo, pulando a capa para múltipla escolha.
 if not ce:pos=raw.find('\f')+1
 for n in range(first,last+1):
  pattern=r'^'+str(n)+(r'[ \t]+(?=\D)' if ce else r'[ \t]*\n')
  found=re.search(pattern,raw[pos:],re.M)
  if not found:report.append({'exam':meta['exam'],'number':n,'status':'numeração não localizada'});continue
  starts[n]=(pos+found.start(),pos+found.end());pos=pos+found.end()
 if meta['key']=='cnu2024-bloco2' or meta['key']=='caixa2024-rs-ti':
  starts={}
  for m in re.finditer(r'^(\d{1,2})[ \t]*\n',raw[raw.find('\f')+1:],re.M):
   n=int(m.group(1));offset=raw.find('\f')+1
   if first<=n<=last:starts[n]=(offset+m.start(),offset+m.end())
  report[:]=[r for r in report if r['exam']!=meta['exam']]
 physical=sorted(start for start,end in starts.values())
 rows=[]
 for n,(start,end) in starts.items():
  if n not in answers:report.append({'exam':meta['exam'],'number':n,'status':'sem gabarito associado'});continue
  stop=next((pos for pos in physical if pos>start),len(raw));body=clean(raw[end:stop]);page=raw[:start].count('\f')+1;endpage=raw[:max(end,stop-1)].count('\f')+1
  if ce:body=re.split(r'(?:\n|(?<=\.))(?:Julgue |No que |A respeito |Com relação |Acerca |Em relação )',body)[0].strip()
  options={};prompt=body
  if not ce:
   parts=re.split(r'\(([ABCDE])\)\s*',body)
   if len(parts)<11 or [parts[i] for i in range(1,10,2)]!=list('ABCDE'):
    report.append({'exam':meta['exam'],'number':n,'status':'alternativas exigem revisão manual'});continue
   prompt=parts[0].strip();options={parts[i]:parts[i+1].strip() for i in range(1,10,2)}
  qid=f"{meta['key']}-{n}";oldid=f'bnb2022-dev-{n}' if meta['key']=='bnb2022-dev' else qid
  rows.append(dict(id=oldid,topic=classify(prompt),prompt=prompt,options=options,answer=answers[n],annulled=answers[n]=='Anulada',official=True,source=f"{meta['institute']} {meta['year']} · {meta['board']} · {meta['exam']} · questão {n}",explanation='Gabarito oficial definitivo. A classificação temática foi gerada automaticamente e pode ser ajustada. Confira a página original para textos de apoio, figuras e formatação.',pdf='/'+item['path'],answerPdf='/'+meta['answerItem']['path'],official_number=n,pdfPages=list(range(page,min(endpage,page+2)+1)),institute=meta['institute'],year=str(meta['year']),board=meta['board'],exam=meta['exam'],type='ce' if ce else 'multiple',requiresOriginal=bool(re.search(r'figura|c[oó]digo|tabela|diagrama|precedente|a seguir|seguinte',body,re.I)),extraction='automática com vínculo ao PDF original'))
 return rows
report=[];allq=[]
def run(pdf,gab,first,last,meta,ce=False,answers=None):
 item=find(pdf);g=find(gab);meta['answerItem']=g;ans=ce_answers(g) if ce else answers
 rows=extract(item,first,last,ans,meta,ce);allq.extend(rows);print(meta['exam'],len(rows),'questões',flush=True)
run('bnb-2022-prova-objetiva-conhecimentos-especificos-cargo-1','bnb-2022-gabarito-definitivo-conhecimentos-especificos-cargo-1',51,120,dict(key='bnb2022-dev',institute='BNB',year=2022,board='Cebraspe',exam='Desenvolvimento de Sistemas'),True)
run('serpro-2023-prova-objetiva-conhecimentos-especificos','serpro-2023-gabarito-definitivo-conhecimentos-especificos',51,120,dict(key='serpro2023-ti',institute='Serpro',year=2023,board='Cebraspe',exam='Analista de Tecnologia'),True)
run('bcb-2024-prova-objetiva-conhecimentos-especificos-cargo-2','bcb-2024-gabarito-definitivo-conhecimentos-especificos-cargo-2',51,120,dict(key='bcb2024-ti',institute='BCB',year=2024,board='Cebraspe',exam='Tecnologia da Informação'),True)
g=find('bndes-2024-provas-objetivas-');
for idx,(fragment,title,key) in enumerate([('ciberseguranca-ee87','Cibersegurança','cyber'),('desenvolvimento-185','Desenvolvimento','dev'),('suporte-5a6','Suporte','sup')],1):
 ans=multi_answers(g,2,idx);run('bndes-2024-analise-de-sistemas-'+fragment,'bndes-2024-provas-objetivas-',36,70,dict(key='bndes2024-'+key,institute='BNDES',year=2024,board='Cesgranrio',exam='Análise de Sistemas - '+title),answers=ans)
# CNU: localizar o trecho específico do Bloco 2 dentro do gabarito consolidado.
g=find('cnu-2024-bloco-2-gabaritos-finais');gt=text(g,True);section=re.split(r'BLOCO 2\s*[–-]',gt)[1];section=re.split(r'BLOCO 3\s*[–-]',section)[0];ans={int(n):a for n,a in re.findall(r'(\d{1,2})\s*-\s*([ABCDE])\b',section)}
run('cnu-2024-bloco-2-prova-10','cnu-2024-bloco-2-gabaritos-finais',1,50,dict(key='cnu2024-bloco2',institute='CNU',year=2024,board='Cesgranrio',exam='Bloco 2 - Tecnologia, Dados e Informação'),answers=ans)
# BB: somente o caderno 1, associado à coluna 1 do gabarito alterado.
bb=next((x for x in LIB if x['title'].startswith('BB 2023') and 'GABARITO 1' in x['title'] and x['status']=='baixado'),None)
bg=next((x for x in LIB if x['title'].startswith('BB 2023') and 'Alterados' in x['title'] and x['status']=='baixado'),None)
if bb and bg:
 s=text(bg,True);section=re.split(r'GABARITO\s*1\b',s)[1];section=re.split(r'GABARITO\s*2\b',section)[0];ans={int(n):('Anulada' if a=='Anulada' else a) for n,a in re.findall(r'(\d{1,2})\s*-\s*(Anulada|[ABCDE])\b',section)}
 allq+=extract(bb,36,70,ans,dict(key='bb2023-ti',institute='BB',year=2023,board='Cesgranrio',exam='Agente de Tecnologia - caderno 1',answerItem=bg))
# Caixa RS: fac-símile público do caderno e gabarito alterado de 07/10/2024.
cp=next((x for x in LIB if x['title'].startswith('CAIXA') and 'Prova oficial' in x['title'] and x['status']=='baixado'),None)
cg=next((x for x in LIB if x['title'].startswith('CAIXA') and 'Gabarito oficial' in x['title'] and x['status']=='baixado'),None)
if cp and cg:
 s=text(cg,True);section=re.split(r'PROVA 2 - TÉCNICO BANCÁRIO NOVO [–-] TECNOLOGIA DA INFORMAÇÃO - GABARITO 1',s)[1]
 ans={int(n):a for n,a in re.findall(r'(\d{1,2})\s*-\s*(Anulada|[ABCDE])\b',section)}
 added=extract(cp,26,60,ans,dict(key='caixa2024-rs-ti',institute='CAIXA',year=2024,board='Cesgranrio',exam='TBN TI - RS - caderno 1',answerItem=cg))
 for q in added:q['explanation']+=' Fac-símiles públicos hospedados no Qconcursos; gabarito alterado em 07/10/2024.';q['sourceHosting']='Cópia pública; documento da Cesgranrio'
 allq+=added
from ampliar_bnb import expand
allq=expand(ROOT,allq,extract)
(ROOT/'seeds/questoes.json').write_text(json.dumps(allq,ensure_ascii=False,indent=2));(OUT/'relatorio_importacao.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print('TOTAL',len(allq),'ANULADAS',sum(q['annulled'] for q in allq),'PENDENTES',len(report))
# Imagens das páginas originais, sem modificar o documento; preservam tabelas, código e figuras.
for pdf in {q['pdf'] for q in allq}:
 folder=ROOT/'materiais/paginas'/Path(pdf).stem;folder.mkdir(parents=True,exist_ok=True)
 if not list(folder.glob('*.jpg')):subprocess.run(['pdftoppm','-jpeg','-jpegopt','quality=80','-scale-to','1600',str(ROOT/pdf.lstrip('/')),str(folder/'pagina')],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 for q in allq:
  if q['pdf']==pdf:
   q['images']=[]
   for number in q['pdfPages']:
    file=next((f for f in folder.glob('pagina-*.jpg') if int(f.stem.split('-')[-1])==number),None)
    if file:q['images'].append('/'+str(file.relative_to(ROOT)))
(ROOT/'seeds/questoes.json').write_text(json.dumps(allq,ensure_ascii=False,indent=2))

from pdf_visuais import upgrade
visual_report=upgrade(ROOT,allq)
(ROOT/'seeds/questoes.json').write_text(json.dumps(allq,ensure_ascii=False,indent=2))
(OUT/'auditoria_visual.json').write_text(json.dumps(dict(total=len(allq),method='Inspeção automática de alternativas vazias; recortes por coordenadas; consulta original nos itens sinalizados',items=visual_report),ensure_ascii=False,indent=2))

from limpar_paginacao import apply
pagination_report=apply(allq)
(ROOT/'seeds/questoes.json').write_text(json.dumps(allq,ensure_ascii=False,indent=2))
(OUT/'auditoria_paginacao.json').write_text(json.dumps(pagination_report,ensure_ascii=False,indent=2))
