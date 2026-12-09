"""Remove apenas cabeçalhos/rodapés reconhecidos; preserva números de alternativas."""
import re

def clean(text):
    text=re.sub(r'\f\d{1,2}\nCONCURSO PÚBLICO\nNACIONAL UNIFICADO\nDADOS E INFORMAÇÃO\nBLOCO 2 - TARDE(?:\nEIXO \d+)?', '\n', text)
    text=re.sub(r'\f\d{1,2}\nBANCO DO BRASIL\nAGENTE DE TECNOLOGIA - Microrregião 158 -TI\s*GABARITO 1','\n',text)
    text=re.sub(r'\nGABARITO 1\s+\d{1,2}\s+AGENTE DE TECNOLOGIA - Microrregião 158 -TI\s+BANCO DO BRASIL\s*$','',text)
    text=re.sub(r'\fAGENTE DE TECNOLOGIA - Microrregião 158 -TI\s+BANCO DO BRASIL\s*$','',text)
    text=re.sub(r'\nEspaço livre\s*$','',text)
    return text.strip()

def apply(rows):
    changed=[]
    for q in rows:
        fields=[]
        result=clean(q['prompt'])
        if result!=q['prompt']:q['prompt']=result;fields.append('prompt')
        for key,value in q.get('options',{}).items():
            result=clean(value)
            if result!=value:q['options'][key]=result;fields.append(key)
        if fields:changed.append(dict(id=q['id'],fields=fields))
    return changed
