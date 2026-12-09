"""Seeds públicos, independentes do SQLite e de qualquer configuração privada."""
import json
QUESTION_FIELDS={'analysisClassification','annulled','answer','answerPdf','board','exam','explanation','extraction','id','images','institute','official','officialClassification','official_number','options','pdf','pdfPages','prompt','requiresOriginal','source','sourceHosting','topic','type','year','subject','context','optionImages','visualReview'}
def official_questions(root):
 rows=json.loads((root/'seeds/questoes.json').read_text())
 if not isinstance(rows,list) or any(not isinstance(q,dict) or q.get('official') is not True or set(q)-QUESTION_FIELDS for q in rows):raise ValueError('O seed deve conter somente questões oficiais e campos públicos. Nunca exporte o banco pessoal para seeds/.')
 if len({q['id'] for q in rows})!=len(rows):raise ValueError('IDs repetidos no seed oficial.')
 return rows
def topics(root):
 rows=json.loads((root/'seeds/conteudos.json').read_text())
 return [{**t,'status':'pendente','notes':''} for t in rows]
