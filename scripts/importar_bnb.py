"""Importa somente itens textuais do BNB 2022; exclui anulados e itens com código/tabelas."""
import subprocess,re,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
lib=json.loads((root/'seeds/biblioteca.json').read_text())
pdf=next(x for x in lib if 'prova-objetiva-conhecimentos-especificos-cargo-1' in x.get('path',''))
gab=next(x for x in lib if 'gabarito-definitivo-conhecimentos-especificos-cargo-1' in x.get('path',''))
raw=subprocess.check_output(['pdftotext','-raw',str(root/pdf['path']),'-']).decode(); raw=re.sub(r'\f?CEBRASPE – BNB – Edital: 2022\n','',raw)
gtext=subprocess.check_output(['pdftotext','-layout',str(root/gab['path']),'-']).decode()
answers={}; nums=[]
for line in gtext.splitlines():
 if line.strip().startswith('Item'): nums=[int(x) for x in re.findall(r'\d+',line)]
 if line.strip().startswith('Gabarito'):
  vals=re.findall(r'\b[CEX]\b',line)
  answers.update(dict(zip(nums,vals)))
starts={n:re.search(r'^'+str(n)+r'\s',raw,re.M) for n in range(51,121)}
assert all(starts.values()) and len(answers)==70
excluded={51,56,57,58,60,61,62,87,88,97,104,106,117,120}
topics=json.loads((root/'seeds/conteudos.json').read_text())
def subject(n):
 terms='Infrastructure as Code' if n==119 else 'Estruturas de controle' if n<=62 else 'Estilos arquiteturais' if n<=66 else 'Cultura e práticas' if n<=70 else 'Contêineres' if n<=72 else 'Integração e APIs' if n<=74 else 'Testes de software' if n==75 else 'Modelos de ciclo' if n==76 else 'Engenharia de requisitos' if n<=81 else 'Metodologias ágeis' if n==82 else 'Métricas e estimativas' if n==83 else 'Testes de software' if n<=86 else 'JavaScript / TypeScript' if n<=90 else 'Desenvolvimento móvel' if n==91 or n==96 else 'Sistemas Operacionais' if n==92 or n==98 else 'Criptografia:' if n<=94 else 'Conceitos de Data Warehouse' if n==95 or n==100 or n==105 or n==110 else 'Bancos NoSQL' if n==99 else 'Modelagem de dados' if n<=102 else 'Projeto relacional' if n==103 else 'SQL (ANSI)' if n<=108 else 'Gerenciamento de transações' if n==109 else 'Modelos de serviço em nuvem'
 return next((t['id'] for t in topics if terms.lower() in t['title'].lower()),topics[-1]['id'])
questions=[]
for n in range(51,121):
 if n in excluded or answers[n]=='X': continue
 start=starts[n].end(); end=starts[n+1].start() if n<120 else len(raw); text=raw[start:end].strip()
 # Cabeçalhos introdutórios do próximo grupo não fazem parte do item.
 text=re.split(r'(?:\n|(?<=\.))(?:Julgue |No que |A respeito |Com relação |Acerca |Em relação )',text)[0].strip()
 questions.append({'id':f'bnb2022-dev-{n}','topic':subject(n),'prompt':text,'source':f'BNB 2022 · Cebraspe · Desenvolvimento · item {n}','answer':'Certo' if answers[n]=='C' else 'Errado','explanation':'Gabarito oficial definitivo do Cebraspe. Esta é uma transcrição de item textual; confira o PDF original para a diagramação. Comentário pedagógico ainda não cadastrado.','pdf':'/'+pdf['path'],'official_number':n})
(root/'dados/questoes-bnb-legadas.json').write_text(json.dumps(questions,ensure_ascii=False,indent=2));print('Importadas',len(questions),'questões textuais; itens anulados e com código/tabela ficam no PDF.')
