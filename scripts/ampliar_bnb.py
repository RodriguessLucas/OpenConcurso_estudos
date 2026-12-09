"""Acervo oficial BNB TI 2022 completo: gerais compartilhados + dois perfis específicos."""
import json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def raw(path):return subprocess.check_output(['pdftotext','-raw',str(path),'-']).decode('utf8')
def answers(path):
    text=subprocess.check_output(['pdftotext','-layout',str(path),'-']).decode('utf8');result={};numbers=[]
    for line in text.splitlines():
        if line.strip().startswith('Item'):numbers=[int(x) for x in re.findall(r'\d+',line)]
        elif line.strip().startswith('Gabarito'):result.update(zip(numbers,re.findall(r'\b[CEX]\b',line)))
    return {n:dict(C='Certo',E='Errado',X='Anulada')[a] for n,a in result.items()}

def expand(root,rows,extract):
    lib=json.loads((root/'seeds/biblioteca.json').read_text())
    find=lambda s:next(x for x in lib if s in x.get('path',''))
    common=find('bnb-2022-prova-objetiva-conhecimentos-gerais-');key=find('bnb-2022-gabarito-definitivo-conhecimentos-gerais-')
    text=raw(root/common['path'])
    general=extract(common,1,50,answers(root/key['path']),dict(key='bnb2022-gerais',institute='BNB',year=2022,board='Cebraspe',exam='Conhecimentos gerais - cargos 1 e 2',answerItem=key),True)
    ranges=[(1,14,'Texto CG1A1-I\n','A respeito das ideias do texto CG1A1-I'),(15,30,'Texto CG1A1-II\n','No que diz respeito aos sentidos e à estrutura do texto CG1A1-II'),(31,34,'Sendo b e n dois números inteiros positivos','31 Sempre'),(35,38,'Certo banco dispõe de uma equipe de 12 analistas','35 Há'),(39,42,'O gerente de determinado banco classifica','39 Sejam'),(43,47,'P: “Eu aceito o risco','43 A proposição'),(48,50,'P: “Não basta que juízes','48 A tabela')]
    contexts={}
    for first,last,start,end in ranges:
        fragment=text.split(start,1)[1].split(end,1)[0];contexts.update({n:(start+fragment).strip() for n in range(first,last+1)})
    # Excluir o contexto seguinte do final de uma assertiva.
    boundaries=[s for _,_,s,_ in ranges]+['Espaço livre']
    for q in general:
        n=q['official_number'];q['context']=contexts[n];q['requiresOriginal']=True
        for boundary in boundaries:q['prompt']=q['prompt'].split(boundary,1)[0].strip()
        q['subject']='Língua Portuguesa' if n<=30 else 'Raciocínio Lógico e Quantitativo'
        q['topic']='t1' if n in [1,2,3,4,5,6,7,15,16,17,18,19,20,27,28] else 't2' if n==22 else 't3' if n in [9,14,21,23,24,25,29] else 't5' if n in [10,11,12,13,30] else 't6' if n==26 else 't4' if n<=30 else 't9' if 35<=n<=42 else 't10' if 31<=n<=34 else 't7'
        q['officialClassification']=dict(area=q['subject'],reference=q['pdf'],source='Bloco de conhecimentos gerais dos cargos 1 e 2; disciplina conferida no caderno e edital BNB 2022')
        q['analysisClassification']=dict(subject='Interpretação e gramática' if n<=30 else 'Contagem, conjuntos e lógica',source='Vinculação por bloco do caderno BNB 2022',confidence='média',evidence=['questão '+str(n)],reviewed=False)
    infra=find('bnb-2022-prova-objetiva-conhecimentos-especificos-cargo-2');ik=find('bnb-2022-gabarito-definitivo-conhecimentos-especificos-cargo-2')
    extra=extract(infra,51,120,answers(root/ik['path']),dict(key='bnb2022-infra',institute='BNB',year=2022,board='Cebraspe',exam='Infraestrutura e Segurança da Informação',answerItem=ik),True)
    for q in extra:
        q['officialClassification']=dict(area=q['exam'],reference=q['pdf'],source='Perfil 2 do caderno e edital BNB TI 2022')
        q['analysisClassification']=dict(subject='A classificar',source='Análise temática assistida por regras',evidence=[],confidence='baixa',reviewed=False)
    lookup={q['id']:q for q in rows};lookup.update({q['id']:q for q in general+extra})
    assert len(general)==50 and len(extra)==70
    return list(lookup.values())
