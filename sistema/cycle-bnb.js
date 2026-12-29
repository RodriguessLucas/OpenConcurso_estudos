// Semana, linha por dia útil. Cada ação associa o tema da matriz às leituras por volume e capítulo.
const cycleTitles=['Sintaxe, lógica, nuvem e dados','Redes, leitura e recuperação','Engenharia e testes','Integração e segurança','Algoritmos e arquitetura','Dados em produção','Linguagens e operação','Entrega de software','Consolidação e segurança']
const cycleDays=[
[[4,'1.7','Circule os verbos, marque as orações e encontre o núcleo do sujeito em cinco frases.'],[7,'2.2 2.3','Construa a tabela de P → Q. Escreva a negação e a contrapositiva sem consultar.'],[38,'8.1 8.2','Distribua SO, runtime e aplicação entre cliente e provedor em IaaS, PaaS e SaaS.'],[32,'7.2 14.2','Desenhe Agência e Conta. Leia mínimos e máximos nos dois sentidos e escolha a chave estrangeira.'],[34,'7.5 14.6','Resolva LEFT JOIN com uma agência sem contas. Compare COUNT(*) e COUNT(id).']],
[[1,'1.1 1.2','Separe afirmação, inferência e extrapolação. Sublinhe a evidência de cada resposta.'],[10,'2.8','Aplique duas taxas sucessivas a R$ 1.000 e calcule a taxa equivalente.'],[45,'12.6 12.4','Calcule rede, broadcast e hosts de uma /28. Compare uma rota /16 com uma /24.'],[39,'8.3 17.5','Dimensione réplicas para a perda de uma zona e diferencie plano de aplicação de infraestrutura.'],[43,'13.1 9.2','Desenhe quatro discos em RAID 5, 6 e 10. Calcule capacidade e simule duas falhas.']],
[[3,'1.5 1.6','Identifique a função de que e de se em trechos diferentes. Reescreva preservando o sentido.'],[8,'2.1 2.4','Negue uma afirmação universal e construa um contraexemplo com dois conjuntos.'],[16,'5.1 5.6','Compare entrega incremental e refinamento iterativo no lançamento de um Pix agendado.'],[17,'5.2','Escolha entre limitar trabalho em andamento e reorganizar um sprint. Justifique.'],[18,'5.3 5.4','Escreva critérios verificáveis para saldo insuficiente, limite exato e duplicidade.']],
[[5,'1.9 1.10','Corrija concordância com sujeito posposto e verbos impessoais. Explique a regência.'],[20,'5.7 5.8','Desenhe testes de fronteira, integração e aceitação. Diferencie TDD e BDD.'],[24,'4.5 4.6','Compare PUT e POST após timeout. Registre o efeito de duas requisições idênticas.'],[25,'4.9 18.1','Desenhe a janela entre commit e confirmação de uma mensagem. Evite crédito duplicado.'],[41,'8.5 10.2','Diferencie token de acesso e ID token. Teste limites e segregação de papéis.']],
[[6,'1.8 1.10','Explique o efeito das vírgulas em relativas restritivas e explicativas. Verifique a crase.'],[9,'2.5 2.6','Enumere o espaço amostral antes e depois de receber uma informação condicional.'],[[11,14],'3.5 3.6 3.9','Sessão dupla. Rastreie um laço e represente a pilha de chamadas. Resolva uma colisão de hash.'],[15,'3.8','Compare busca linear e binária. Explique o custo de manter os dados ordenados.'],[22,'4.1 4.2','Redesenhe uma transferência em camadas e em serviços. Localize a fronteira transacional.']],
[[33,'7.3 14.3','Liste chaves candidatas e dependências. Diferencie 3FN de BCNF.'],[35,'7.6 14.5','Intercale duas transações. Identifique a anomalia e explique quando repetir a operação.'],[36,'7.8 14.12','Escolha documento, grafo ou chave-valor para três consultas. Defina o custo de cada escolha.'],[37,'7.10 7.11 14.10','Declare o grão de um fato e calcule o saldo de fechamento sem somar datas.'],[44,'11.5 11.6','Simule uma troca de contexto e conte páginas para um intervalo que cruza uma fronteira.']],
[[2,'1.3','Justifique a acentuação de dez palavras e registre os pares que confundiu.'],[[12,13],'3.7 4.3','Sessão dupla. Preveja o despacho de um método e separe criação de objetos de comportamento.'],[28,'6.3 6.4','Compare injeção de dependência em Java e .NET. Delimite a transação de uma operação.'],[29,'6.5','Ordene callbacks, promessas e código síncrono. Explique a árvore do documento.'],[30,'6.6 15.5','Preveja a saída de uma mutação e uma reatribuição. Trate entradas JSON ausentes.']],
[[19,'5.9','Separe estimativa relativa de tamanho funcional. Refaça a conta com outra velocidade.'],[21,'4.4 6.9','Refatore uma validação duplicada mantendo testes de caracterização.'],[23,'4.2 18.4','Decida entre nova tentativa, compensação e interrupção temporária de chamadas.'],[27,'17.2 17.4','Desenhe uma entrega com teste, artefato imutável, aprovação e reversão.'],[26,'17.6 19.3','Calcule indisponibilidade durante uma atualização e identifique quando retirar tráfego.']],
[[31,'6.8 6.11 6.12','Compare automação por regras e classificação aprendida. Identifique um falso positivo.'],[40,'10.5 10.12','Associe risco, controle preventivo e teste de regressão em uma consulta de extrato.'],[42,'10.3 10.4','Separe sigilo, integridade e identidade. Confira nome do serviço e validade do certificado.'],[46,'10.7 10.10','Escolha entre filtro de rede e WAF. Registre só os dados necessários para auditoria.'],[47,'16.8 18.2 19.4','Separe restauração do serviço, análise da causa e gestão da mudança. Refaça os três piores temas.']]
]
const cycleWeeks=cycleDays.map(w=>w.flatMap(d=>d[0]))
const cycleTests=['Sintaxe, condicionais, nuvem, DER e SQL','Português, taxas, CIDR, escala e RAID','Argumentos, métodos ágeis e requisitos','Testes, APIs, mensagens e identidade','Probabilidade, algoritmos e arquitetura','SQL, isolamento, BI e sistema operacional','Orientação a objetos, Java, web e Python','Qualidade, estimativas, Git e contêineres','Diagnóstico misto com questões diferentes do teste inicial']
function cycleStart(){
 const stored=localStorage.getItem('bnbMonday4')
 const d=new Date()
 d.setDate(d.getDate()+(8-d.getDay())%7)
 return stored||[d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-')
}
const cycleRoutines={
 1:'10 min de revisão, 25 de teoria, 20 de questões e 5 de registro. Em sessão dupla, faça 90 min ou divida o bloco.',
 2:'20 min de revisão, 40 de teoria, 45 de prática e 15 de correção. Meta de 10 questões.',
 4:'Primeiras 2 h no roteiro essencial. Depois 45 min de ampliação, 50 de questões e 25 de correção.',
 6:'Siga o roteiro de 4 h e acrescente 45 min de laboratório, 45 de treino cronometrado e 30 para refazer erros.'
}
function cycleSchedule({line,book,done,topicName,start,practice=null}){
 const hours=Number(localStorage.getItem('bnbHours4'))||1
 const controls=`<section class="card cycle-settings"><h3>Planeje os dias</h3><div class="row"><label>Primeira segunda-feira <input type="date" id="cycle-start" value="${start}" min="2020-01-06" step="7"></label><label>Rotina de segunda a sexta <select id="cycle-hours">${[1,2,4,6].map(h=>`<option value="${h}" ${hours===h?'selected':''}>${h} h por dia</option>`).join('')}</select></label></div>
 <p>${cycleRoutines[hours]} Sábado, simulado de 90 min. Domingo livre.</p><small>As datas abaixo são o plano. Se estudar em outro dia, prevalecem as revisões registradas na data real. Alterar a segunda-feira não move o histórico. As leituras extras completam os capítulos da coleção.</small></section>`
 const base=new Date(start+'T12:00:00')
 const date=i=>{const d=new Date(base);d.setDate(base.getDate()+i);return d.toLocaleDateString('pt-BR',{day:'2-digit',month:'2-digit'})}
 const days=['Segunda','Terça','Quarta','Quinta','Sexta','Sábado','Domingo']
 const next=cycleWeeks.findIndex(w=>w.some(n=>!done[n]))
 function reviews(i){
  return [1,7,21].map(g=>{
   const k=i-g, lesson=cycleDays[Math.floor(k/7)]?.[k%7]
   if(!lesson)return ''
   return `<div class="cycle-review"><b>+${g}d</b> ${[].concat(lesson[0]).map(topicName).join(' e ')} · ${g===1?'recorde a regra sem olhar':g===7?'refaça dois erros':'resolva duas inéditas'} ${practice?practice([].concat(lesson[0]),g):''}</div>`
  }).join('')
 }
 const calendar=cycleDays.map((week,w)=>`<details class="card bnb-week" ${w===next?'open':''}><summary>Semana ${w+1} · ${cycleTitles[w]}<span>${cycleWeeks[w].filter(n=>done[n]).length} / ${cycleWeeks[w].length}</span></summary>${days.map((day,d)=>{
  const i=w*7+d,lesson=week[d],double=Array.isArray(lesson?.[0])
  return `<section class="cycle-day"><strong>${day} · ${date(i)} · ${d===6?'Descanso':d===5||double&&hours===1?'90 min':hours+' h'}</strong>
  ${reviews(i)}
  ${lesson?`<p>${lesson[2]}</p><div class="row">${lesson[1].split(' ').map(book).join(' ')}</div>${[].concat(lesson[0]).map(line).join('')}<details ${hours>=4?'open':''}><summary>Ampliar a sessão</summary><div class="row">${cycleExtra[w*5+d].map(book).join(' ')}</div></details>`:d===5?`<p>${cycleTests[w]}. Faça 20 questões em 45 min, corrija em 35 e reserve 10 para a próxima semana. Priorize erros e chutes.</p>${practice?practice(w===8?cycleWeeks.flat():cycleWeeks[w],0,w+1):''}`:'<p>Deixe separado o material da segunda-feira. Sem conteúdo novo.</p>'}</section>`
 }).join('')}</details>`).join('')
 return controls+calendar+'<details class="card bnb-week"><summary>Após a semana 9 · revisões restantes</summary>'+Array.from({length:21},(_,j)=>reviews(j+63)?'<p><b>'+date(j+63)+'</b></p>'+reviews(j+63):'').join('')+'</details>'
}
// Leituras de ampliação
const cycleExtra=[["1.4"], ["2.7"], ["8.4", "8.6"], ["7.1", "14.1"], ["7.4", "7.7"], ["1.11"], ["12.1"], ["12.2", "12.3", "12.5"], ["17.3", "17.9"], ["13.2", "13.3", "13.4"], ["12.7"], ["12.8"], ["5.5", "16.1"], ["16.2", "16.3"], ["16.4", "16.5"], ["12.9"], ["10.1", "10.6"], ["4.7", "4.8"], ["18.3"], ["10.11", "10.13"], ["12.10"], ["12.11"], ["3.1", "3.2", "3.3"], ["3.4", "9.1"], ["4.10", "9.3", "9.4"], ["14.4", "7.12"], ["14.7", "14.8"], ["7.9", "14.11"], ["14.9", "13.5"], ["11.1", "11.2", "11.3"], ["11.4", "11.7"], ["11.8", "11.9"], ["6.1", "6.2"], ["6.7", "15.1"], ["15.2", "15.3", "15.4"], ["16.6", "16.7"], ["16.9", "17.1"], ["17.7", "17.8"], ["13.6", "13.7"], ["19.1", "19.2"], ["13.8", "13.9"], ["10.8", "10.9"], ["6.10", "10.14"], ["10.15"], ["11.10"]]
