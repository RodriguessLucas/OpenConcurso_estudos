from pathlib import Path
import json,subprocess,hashlib,re,collections
root=Path(__file__).resolve().parents[1];lib=json.loads((root/'seeds/biblioteca.json').read_text());ok=[x for x in lib if x['status']=='baixado'];pending=[x for x in lib if x['status']!='baixado'];pages=0
for x in ok:
 p=root/x['path'];assert p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256']
 if x.get('format')=='pdf':
  r=subprocess.run(['pdfinfo',str(p)],capture_output=True,text=True,check=True);pages+=int(re.search(r'Pages:\s+(\d+)',r.stdout)[1])
qs=json.loads((root/'seeds/questoes.json').read_text());lines=['# Catálogo local de materiais','',f"{len(ok)} arquivos baixados; {sum(x.get('format')=='pdf' for x in ok)} PDFs; {pages} páginas nos PDFs.",'',f"Banco interativo: {len(qs)} questões extraídas; {sum(q.get('annulled',False) for q in qs)} anuladas ficam fora dos simulados.",'','## Questões por órgão','']
for org,n in sorted(collections.Counter(q['institute'] for q in qs).items()):lines.append(f'- {org}: {n} questões.')
lines+=['','## Materiais disponíveis','']
for x in ok:lines.append(f"- [{x['title']}]({x['path']}) — {x['format'].upper()}, {x['bytes']//1024} KB. [Origem]({x['url']})."+(' Hospedagem: '+x['source_hosting']+'.' if x.get('source_hosting') else ''))
lines+=['','## Pendentes','']
for x in pending:lines.append(f"- [{x['title']}]({x['url']}) — download não concluído. Consulte o catálogo JSON para o erro.")
(root/'CATALOGO.md').write_text('\n'.join(lines)+'\n');print(len(ok),'materiais;',len(qs),'questões;',len(pending),'pendentes')
