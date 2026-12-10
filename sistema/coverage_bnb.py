"""Conferência qualitativa datada; não confundir ocorrência com cobertura."""
AREAS=[
 ('Língua Portuguesa','parcial','Há trechos e questões; falta uma sequência didática completa.','Ortografia, coesão, regência, crase e reescrita precisam de material mais completo.','concordância'),
 ('Raciocínio Lógico e Quantitativo','parcial','OBMEP ajuda em contagem e probabilidade; amostras cobrem apenas parte da lógica.','Argumentação, lógica de primeira ordem e problemas geométricos/matriciais precisam de conferência e complementação.','probabilidade'),
 ('Lógica de Programação','lacuna prioritária','Ocorrências em sumários não equivalem a aulas de algoritmos.','Construção de algoritmos, recursão, ordenação, pesquisa e hashing precisam de teoria sequenciada e exemplos.','recursividade'),
 ('Arquitetura de Software','parcial','Há referências de APIs, Git, Docker e práticas de aplicações.','ESB, XSLT, UDDI, WSDL e RMI aparecem no sumário da amostra, sem explicação suficiente identificada.','microsserviços'),
 ('Engenharia de Software','parcial','Guia Scrum completo e referências sobre Kanban e engenharia ajudam nos fundamentos.','IFPUG/NESMA, ATDD, storytelling e testes precisam de aprofundamento; páginas iniciais de sites não equivalem ao livro inteiro.','Scrum'),
 ('Linguagens e Tecnologias','parcial','Há referências de Java, Spring, Python e web, com cobertura desigual.','Não há base teórica suficiente identificada para Ionic, RPA e Low/No Code; complementar .NET, mobile e concorrência.','Java'),
 ('Bancos de Dados','fundamentos mais fortes','Dois livros e documentação PostgreSQL oferecem base de modelagem, normalização e SQL.','Complementar DAMA-DMBoK, ETL, governança, BI, NoSQL e administração específica de DB2/SQL Server; livros de 2012/2013 exigem atualização.','normalização'),
 ('Computação em Nuvem','lacuna prioritária','Referências de arquitetura não demonstram uma trilha completa de nuvem.','IaaS/PaaS/SaaS, regiões/zonas, identidade, conformidade e IaC precisam de conteúdo didático verificado.','IaaS')]
def report(root):
 import content_locator
 areas=[]
 for title,status,strength,gaps,query in AREAS:
  r=content_locator.search(root,dict(query=query,kind='reference'));seen=set();examples=[]
  for x in r['results']:
   if x['path'] not in seen:seen.add(x['path']);examples.append(x)
   if len(examples)==2:break
  areas.append(dict(title=title,status=status,strength=strength,gaps=gaps,query=query,examples=examples))
 return dict(title='Cobertura de referência — BNB TI / Desenvolvimento',reviewedAt='2026-12-10',baseline='Edital nº 1, de 22/09/2022 — perfil Desenvolvimento; conhecimentos gerais e específicos, páginas físicas 27–28.',source='https://cdn.cebraspe.org.br/concursos/banco_do_nordeste_22/arquivos/ED_1_2022_BNB_ABERTURA.PDF#page=27',summary='Cobertura parcial. O acervo atual ajuda em fundamentos e prática, mas não sustenta afirmar cobertura integral ou preparação suficiente em todo o edital.',notice='Avaliação qualitativa do acervo existente em 10/12/2026, não certificação pedagógica. Exemplos abaixo são buscas atuais por termos; podem ser sumários ou menções. A grade pré-edital 2026 é planejamento, não um novo edital oficial. Materiais adicionados depois desta análise exigem nova revisão.',areas=areas)
