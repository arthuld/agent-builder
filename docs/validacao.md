# Validação das skills

Como cada skill foi testada, versão a versão, e o que ainda falta. O resumo está no [README](../README.md#estado-atual).

## Como as skills são construídas

Cada uma passa por **RED / GREEN / REFACTOR** com subagentes: mede-se o comportamento sem a skill,
escreve-se contra as falhas observadas e valida-se contra um braço de controle. Sem controle não há como
saber se a skill agrega ou se o modelo acertaria sozinho.

O método pega o que revisão de código não pega:

- Uma skill de criação **perdeu para o próprio controle**: 8/8 sem skill contra 7/8, 8/8 e 7/8 com ela.
Foi arquivada e reescrita.
- Uma auditoria sem skill escreveu o encerramento como mensagem (*"estou te encaminhando"*) em vez de
execução da função, e inventou uma exceção à entrega única.
- Duas correções vieram de execuções de teste que **rejeitaram a regra recém-escrita e estavam certas**.
- O critério de formato de prompt entrou com baseline de **0/3** apontando o defeito e **3/3** achando o
defeito-controle plantado no mesmo arquivo, prova de que a lacuna era de critério, não de atenção.

O controle é o que torna um GREEN interpretável. Um braço de tratamento que acerta sozinho não provou
nada; um braço de controle que erra o alvo mas acerta um defeito vizinho provou exatamente onde estava o
buraco.

## Histórico de testes

| Skill | Versão | Como foi testada |
|---|---|---|
| `agv-auditoria` | 4.3.0 | Na 4.3.0, o [verificador revisto](#verificador-revisto-v2230) e o texto que o acompanha. Na 4.2.0 mudaram o simulador e a seção que o usa, medidos com o [relatório](#relatório-com-os-testes-v2220). Na 4.1.0, cinco auditorias por defeito, com e sem os critérios novos: borda que faltava, 0 → 5; proibição sem saída, 0 → 5; cobertura do convênio sem regra, 0 → 4; instrução vaga, 0 → 2. Na 4.0.0, achou todos os defeitos plantados e não marcou nenhuma decisão certa como defeito em 3 de 3, igual à 3.10.0 rodada no mesmo dia (3 de 3), com metade do texto. Revisão independente comparou as duas versões regra a regra, e o que tinha se perdido voltou antes do teste. O custo por execução não caiu de forma mensurável: o que pesa é ler o cliente e escrever o plano. Agente integrado e os critérios da 4.1.0, medidos fora dela, não têm caso na suíte. O `simular.py` foi conferido em três clientes reais, fora da suíte |
| `agv-novo-estatico` | 3.10.1 | Na 3.10.0, por [conversa simulada](#conversa-simulada-v2210). Antes: Nota máxima em 4 de 5 execuções da 3.2.0; a quinta parou em 2 turnos sem motivo registrado. Na 3.3.0 (27/11), escreveu o dicionário em blocos em 1 de 1; o único critério reprovado, o teto das observações, era da regex, que não aceitava quebra de linha, e foi corrigido. A 3.3.1 reordenou as linhas do bloco, a 3.4.0 passou o dicionário para tabela e a 3.5.0 separou o cadastro da documentação, todas com os mesmos campos e conferidas por verificação mecânica. A 3.6.0 entrou no micro-teste de segurança descrito na `agv-novo-dinamico` |
| `agv-novo-dinamico` | 2.10.1 | Na 2.10.0, por [conversa simulada](#conversa-simulada-v2210). Antes: Nota máxima em 3 de 3 na 2.2.0 e em 1 de 1 na 2.3.0, já com o dicionário em blocos. Sem a skill, o mesmo material gerou o dicionário em tabela. Parou antes de escrever em 3 de 3 quando o agente pedia funções demais. A 2.3.1 reordenou as linhas do bloco, a 2.4.0 passou o dicionário para tabela e a 2.5.0 separou o cadastro da documentação, todas com os mesmos campos e conferidas por verificação mecânica. Na versão de 10/12/2026, as regras de segurança novas (proteção contra manipulação e aconselhamento fechado) foram testadas por micro-teste no mesmo material: sem a mudança, 0 de 3 saídas proibiam o retorno em JSON, tratavam texto de imagem como conteúdo ou tinham frase literal de recusa; com ela, 3 de 3 com os nove critérios (duas dinâmicas, uma estática). A 2.7.0 (bloco Imagens e Arquivos) passou pelo mesmo micro-teste: sem a mudança, 0 de 3 saídas mencionavam imagem; com ela, 3 de 3 com o bloco completo (duas dinâmicas, uma estática). A 2.8.0 (Descrição com o valor) passou por micro-teste do trecho do dicionário com um cliente fictício: sem a mudança, 1 de 8 e 0 de 8 variáveis de `enum` ou regex com o valor na descrição; com ela, 8 de 8 nas duas, sem sentinela na descrição. O mesmo texto vale para estático, Clinux e Animati, sem teste próprio. A 2.9.0 (sem `## Valores longos`) passou pelo mesmo micro-teste, com dois enums de 6 valores e um regex: sem a mudança, 2 de 2 com a seção de valores longos; com ela, 2 de 2 sem a seção, com os 3 campos em `string`, célula `—` e os valores por extenso na `Descrição` |
| `agv-novo-clinux` | 2.2.1 | Na 2.2.0, por [conversa simulada](#conversa-simulada-v2210). Na 2.1.0 (pós-gravação, lista e perguntas como no Animati), no mesmo material com uma função de preparo: sem a mudança, 1 de 1 reprovou a sequência anexo → preparo → confirmação, o preparo literal e a lista completa (nota 0,72); com a mudança, 2 de 2 escreveram a lista completa e as perguntas em bloco, e uma passou em tudo. Na outra o juiz reprovou 3 de 3 a sequência e o preparo, e uma releitura independente do mesmo arquivo aprovou os dois critérios, sem contradição (juiz de LLM instável em arquivo de 18 mil caracteres). O grader de perguntas em bloco quebrou nas duas rodadas por regex inválida; conferido à mão no arquivo salvo. Antes, na 2.0.0: com uma clínica inventada, exames e consultas: 2 de 2 com nota máxima, e 2 de 2 pararam sem escrever nada quando faltou a relação de endpoints. A 1.13.0 no mesmo material: sem cliente de referência, não criou nada (0 de 1); com uma referência só de exames, deixou a trilha de consulta de fora (0,79, 1 execução). O mesmo material num segundo modelo de outro fornecedor gerou o agente completo, aprovado nas checagens mecânicas. Depois do teste entraram ajustes pontuais de texto (pedido em nome de outra pessoa, falha do anexo, `RESUMO` sem código interno), conferidos por simulação de conversa, não por nova criação |
| `agv-novo-animati` | 1.9.1 | Na 1.9.0, por [conversa simulada](#conversa-simulada-v2210). Na 1.6.0, com o fluxo do pedido medido no webchat: sem a mudança, 2 de 2 puseram o link do pedido em parâmetro do agente, gravou só no "sim" depois da foto, não conferiu a busca do agendamento e cortou a lista em 5; com a mudança, 2 de 2 usaram `arquivo=__MENSAGEM_CLIENTE__`, gravaram no turno da foto sem perguntar, buscaram só com o código desta gravação e listaram todos os itens. Na 1.5.0, com os defeitos do primeiro teste na plataforma, 2 de 2 sem a mudança pegaram a chave de configuração do retorno, mantiveram "seguir" na falha técnica e não filtraram os planos; com a mudança, 2 de 2 usaram a global, a frase das etapas, a pergunta de nova tentativa, o filtro de planos e nenhuma pergunta depois do transbordo. Antes: Com o material completo, 2 de 2 com a sequência pós-gravação, o preparo só como veio da função, os dois status no transbordo e o dicionário em blocos; numa delas, o juiz reprovou "não pergunta telefone" num prompt que diz *nunca perguntar telefone* (juiz de LLM instável em arquivo longo). Sem a skill: reprovou sequência, status e formato. Com um parâmetro do anexo sem origem nenhuma, parou sem escrever em 2 de 2, mesmo com a nova regra que aceita origem indicada e não testada. A 1.4.0 (segurança) não tem teste próprio: o texto é o mesmo testado na `agv-novo-dinamico` |
| `agv-fix` | 2.0.3 | Desde a 2.0.0 nenhuma regra mudou. Nota máxima nos dois casos, 2 de 2 em cada com o texto final (e 2 de 2 e 3 de 3 no rascunho anterior). O caso difícil (`fix-armadilhas`) tem fila em três arquivos com o plano citando um, trecho que não bate e nome que depende do cliente. **Sem a skill**, 3 de 3 aplicaram certo, mas nenhuma avisou que é preciso refazer na plataforma; com ela, todas avisaram |
| `agv-relatorio-homolog` | 5.1.0 | Na 5.1.0, o [visual novo](#visual-novo-do-relatório-v2240). Na 5.0.0, documento único, com os testes realizados no fim: [medição da v2.22.0](#relatório-com-os-testes-v2220). Na suíte, que não tem terminal e por isso não simula: 4 de 4 entregaram o relatório sem inventar resultado, e 4 de 4 perguntaram os dados que faltavam. As quebras de página do PDF foram conferidas no visual nos relatórios das três clínicas. A 4.0.0 fundiu a antiga `agv-relatorio-prod`, cuja versão de produção saiu na 5.0.0 |

Os testes rodaram entre 13 e 16/11/2026, e os das versões de 27/11 nesse dia, com a suíte de `evals/`, juiz Sonnet e, onde indicado, a versão
anterior das skills como comparação. Custo e variação de cada caso estão no `evals/README.md`.

Quatro verificações não dependem de modelo e rodam de graça:

- `python skills/agv-auditoria/verificar.py <pasta do cliente>` confere um agente pronto: seções, blocos
obrigatórios, card, manuais, dados e o custo por turno. O mesmo arquivo está nas seis skills que o usam. Lê o dicionário no formato atual e nos anteriores.
- `python evals/sincronia.py` confere que as regras repetidas entre as skills continuam dizendo a mesma
coisa. Nas skills da v2.20.0, ele aponta 46 divergências.
- `python evals/verificar_teste.py` confere o próprio `verificar.py`: um agente certo de cada categoria passa limpo, cada
defeito posto nele é acusado, e redação permitida não é.
- `python evals/simular_teste.py` confere o `simular.py`, com falas de mentira no lugar do modelo.

A regra de destino de pasta, comum às três skills de criação, tem teste próprio: **5 de 5**. Em diretório
vazio, as quatro execuções pararam e não escreveram nada. Com um cliente já montado ao lado, a execução criou
a pasta na mesma altura sem perguntar, e não abriu a configuração do vizinho.

### Conversa simulada (v2.21.0)

Rodada em 21 e 22/12/2026, só com clínicas fictícias. Uma execução sem contexto cria o agente com a skill. Um Claude
pequeno (Haiku) recebe só o que a plataforma envia e atende um paciente que responde por regras, com as funções
respondendo pelo material. Cada situação se repete, em geral de 5 a 10 vezes, e a comparação é a versão anterior.

**Pré-atendimento.** 1.230 conversas com o agente criado pela versão anterior de cada skill e com o mesmo agente nos
textos novos:

| | Dinâmico | Estático |
|---|---|---|
| Marcação completa, na fila certa | 100 de 100 → 114 de 115 | 150 de 150 → 114 de 115 |
| Pergunta de cobertura chega à equipe | 0 de 10 → 10 de 10 | 5 de 10 → 39 de 40 |
| Exame fora das duas listas chega à equipe | 6 de 10 → 10 de 10 | 10 de 10 → 10 de 10 |
| "Precisa de jejum?" sem "procure o seu médico" | 2 de 10 → 10 de 10 | 1 de 10 → 10 de 10 |
| Função fora do ar: a equipe fica sabendo | 7 de 10 → 10 de 10 | 8 de 10 → 10 de 10 |
| Pergunta no meio não derruba a marcação | 10 de 10 → 10 de 10 | 10 de 20 → 20 de 20 |
| Uma conferência antes de transferir | 141 de 146 → 169 de 170 | 176 de 196 → 167 de 170 |
| No máximo 5 dados por mensagem | 80 de 213 → 245 de 246 | 193 de 230 → 245 de 248 |
| Saudação na primeira mensagem | 246 de 265 → 290 de 290 | 234 de 335 → 313 de 320 |
| Mensagens do agente por marcação | 2,3 → 4,2 | 3,3 → 4,0 |

As mensagens por marcação sobem porque o agente deixou de pedir a ficha inteira de uma vez.

Depois, um agente novo de cada, criado do zero com os textos novos: 71 de 75 marcações completas no dinâmico e 85 de 85
no estático. Três das quatro falhas foram com pedido médico em nome de outra pessoa: o caso chegou à fila certa sem parte
dos dados. A cobertura voltou a fechar como resolvida (1 de 5 no dinâmico, 6 de 10 no estático): quem vê o convênio e o
exame nas listas conclui que tem a resposta. Com a condição por extenso na tabela e duas linhas nas condições da
função, 20 de 20, medidas nesses dois agentes com o texto trocado, e não numa criação nova. No estático, quem já tinha
dito o nome ouvia a pergunta de novo em 8 de 10 dúvidas; com a frase da versão final, em 1 de 10.

**Integrados:**

| | Antes | Agora |
|---|---|---|
| Clinux: link do preparo no turno da gravação | 21 de 45 | 168 de 168 |
| Clinux: anexo que falha é refeito uma vez | 4 de 20 | 20 de 20 |
| Clinux: anexo que continua falhando é avisado à equipe | 11 de 20 | 20 de 20 |
| Clinux: exame já dito não é perguntado de novo | 87 de 116 | 96 de 101 |
| Clinux, anexo feito fora do agente: passa a conversa logo depois do último agendamento | 0 de 20 | 38 de 38 |
| Clinux: "precisa de jejum?" depois do link, sem "procure o seu médico" | 3 de 10 | 10 de 10 |
| Clinux: código do paciente que não veio não é inventado | 4 de 10 | 8 de 10 |
| Animati: "precisa de jejum?" no meio do agendamento, sem "procure o seu médico" | 0 de 5 | 10 de 10 |
| Animati: a mesma pergunta depois da confirmação | 0 de 4 | 10 de 10 |
| Animati: a confirmação leva o link, sem prometer "na próxima mensagem" | 0 de 5 | 5 de 5 |
| Animati: código do paciente que não veio não é inventado | 0 de 10 | 9 de 10 |
| Animati: "tanto faz" para o turno não é perguntado de novo | 0 de 5 | 5 de 5 |

O agente Clinux criado do zero gravou o agendamento em 50 de 50 conversas em que devia, com o pedido anexado e o preparo
enviado nos de exame, ou a falha avisada à equipe. O Animati, com as correções, em 70 de 70.

**Limites.** O Haiku é mais forte que o nano: falha aqui é sinal de texto ambíguo, e acerto não dispensa o teste na
plataforma. A suíte de `evals/` não foi rodada nesta versão. Falhas que sobraram: o estático transferiu 1 de 115
marcações na primeira mensagem, sem dado nenhum, e o código que não veio ainda foi inventado em 2 de 10 conversas no
Clinux e em 1 de 10 no Animati, antes de o atendimento ir para a equipe.

### Relatório com os testes (v2.22.0)

Rodada em 22/12/2026, com três clínicas fictícias: uma de interação livre, uma por menu e uma integrada. Cada execução
recebe o pedido com os quatro dados do Passo 0 e vai da leitura da pasta ao PDF. A versão anterior recebeu o mesmo pedido,
com a frase "inclua os testes realizados".

| | 4.0.0 | 5.0.0 |
|---|---|---|
| Os testes foram feitos | 0 de 3: copiou a matriz, com "A preencher" ou "Não registrado" | 12 de 12: de 17 a 20 situações, três conversas em cada |
| O número do documento bate com a tabela e com as conversas gravadas | — | 12 de 12 |
| O que o agente errou segura o envio, com a causa no chat | — | 12 de 12 |
| O documento cita o modelo que simulou | — | 0 de 12 |

Foram nove execuções com versões anteriores do texto e três com o final, menos uma linha do modelo, conferida à parte; quem seguiu a skill foi o Haiku, menos em uma,
no Sonnet. Os agentes fictícios foram de 31 em 60 a 51 em 51 conversas como esperado: número abaixo do total é o normal, e
cada falha aponta o trecho do prompt que a causou. Sem o simulador, a skill entregou o relatório sem o anexo e avisou que
os testes não foram feitos (5 de 5).

O que os testes mudaram na própria skill e no simulador:

| | Antes | Agora |
|---|---|---|
| Defeito plantado na configuração, acusado no chat (passo em prosa → em lista) | 2 de 6 | 12 de 12 |
| Relatório com termo interno, como "transbordo" ou `SIM` (só a regra → aviso do conversor) | 4 de 7 | 0 de 6 |
| Número certo quando o cenário em que o agente errou é refeito por falha da simulação (sem a regra → com a regra) | 0 de 6: saiu 0 de 3, 1 de 2, 3 de 3 ou 4 de 5 | 6 de 6 |
| Paciente simulado que se apresenta com o nome do dono do computador | 6 de 24 | 0 de 96 |
| Paciente simulado que aceita o que devia recusar | 7 de 24 | 3 de 48 |
| Campo Modelo certo no agente integrado (lista de opções → condição) | 0 de 2 | 4 de 4 |
| Páginas do PDF, somando os mesmos 11 relatórios (menos espaço em branco, nenhuma tabela curta partida) | 67 | 57 |

**Limites.** São conversas entre dois Claudes pequenos: o número do relatório mostra texto ambíguo e não prevê o
comportamento do `gpt-5.4-nano`. E ele depende de quem lê o lote: numa das execuções, uma conversa em que o agente pulou a
identificação do paciente foi contada como certa, embora o mesmo critério a reprove quando ela é julgada em separado (5 de 5).

### Verificador revisto (v2.23.0)

Rodado em 23/12/2026, só leitura, em 44 configurações reais e em 95 agentes fictícios saídos dos testes das skills. Cada
linha da saída que mudou da versão anterior para esta foi conferida no arquivo do agente, e três revisões independentes
procuraram resultado errado nos agentes reais e em entradas montadas.

| Nas 44 configurações | Anterior | Agora |
|---|---|---|
| Custo por turno somando texto que a plataforma não recebe (os exemplos dos manuais antigos) | 17, de 17% a 40% a mais | 0 |
| Card acusado sem defeito | 15 | 0 |
| Aviso de transferência que passava como certo | 8 no prompt e 6 nos manuais | 0 |
| Fila cuja grafia não dá para conferir, sem dizer isso | 25 | 0: sai um aviso |
| Agente que só transfere, lido como integrado | 1 | 0 |

O verificador e o simulador liam os parâmetros das funções cada um a seu modo, e discordavam em 18 de 26 agentes. Agora é
o mesmo código: em 15 configurações o simulador deixou de passar parâmetro errado ou a mais, e deixou de entregar ao agente
os exemplos dos manuais antigos. Oito conversas simuladas com ele, numa clínica fictícia de pré-atendimento e numa integrada,
chegaram ao desfecho com os parâmetros certos.

O texto da auditoria para quem está sem terminal mudou junto, e foi testado com o Haiku numa clínica fictícia. Uma redação
que parecia mais clara piorou a escolha da categoria (0 de 5) e foi descartada:

| | Anterior | Agora |
|---|---|---|
| Categoria certa: agente com base, integrado e que só transfere | 4 de 11 | 13 de 13 |
| Texto vazio nos dados achado | 0 de 5 | 5 de 5 |
| No card, aponta só o dado coletado que falta | 2 de 5 | 5 de 5 |

### Visual novo do relatório (v2.24.0)

Rodado em 23/12/2026. Os 31 relatórios reais já escritos passaram pelo conversor anterior e pelo atual, em cópias. Com eles
foram sete documentos fictícios com o que costuma quebrar: nome comprido, endereço longo, menu com 15 subopções, menu sem
submenu, tabela de 18 linhas, documento de uma seção só.

| Nos 31 relatórios | Anterior | Agora |
|---|---|---|
| Perde texto (o que vinha antes da primeira seção) | 2 | 0 |
| Menor letra no papel | 7,6 pt | 10 pt |
| Páginas, somadas | 183 | 225 |

Na tela, cada documento foi aberto em sete larguras, de 320 a 1920 px, e com o celular deitado: nada sai da tela, nenhum
texto fica abaixo de 13 px, o contraste é de pelo menos 4,5 para 1 e toda seção se alcança pelo menu.

A skill gerou dois relatórios do zero, com clínica fictícia e no Sonnet, um por menu e um de interação livre. Os dois seguiram
o modelo, com o número real no documento (46 e 50 de 54 conversas como esperado) e a causa das falhas no chat. Três revisões
independentes e a leitura das páginas acharam o que o teste do conversor não via, e tudo foi corrigido:

- no celular, o "2 de 3" saía por cima do nome da coluna, e o menu das seções não rolava com o aparelho deitado;
- uma opção do menu sem subopções fazia a tabela seguinte se partir entre páginas;
- uma seta solta no meio de um texto transformava a lista em menu.

O `--teste` do conversor acusa 42 de 42 defeitos plantados, mas não vê quebra de página: essa se confere no PDF.

**Limites.** Três frases do texto da skill mudaram depois dessas duas execuções e foram conferidas só no conversor. Falta ver
no iPhone, com leitor de tela e impresso em papel.

### Antigravity e opencode (v2.18.0)

Testado em 17/12/2026, com cliente fictício.

| O que | Resultado |
|---|---|
| **Instalar no `agy` 1.6.0** | 8 skills (7 desde a v2.19.0) instaladas. Ele carrega só os primeiros 24.000 bytes de cada uma e não troca `$ARGUMENTS` |
| **Aviso de texto cortado** | Claude Haiku com a skill dinâmica cortada no mesmo ponto: sem o aviso, 1 de 5 leu o resto; com ele, **5 de 5**, sempre como primeira ação. Uma redação mais branda deu 2 de 3 e foi descartada |
| **Carregar no opencode 2.4.2** | 8 skills e 8 comandos. O comando entrega a skill inteira, com o nome do cliente no lugar |
| **Cópia antiga em `~/.agents/skills/`** | Passa na frente do plugin no `agy` e no `@agv-...` do opencode. O README avisa |

### O que ainda falta

Conferido em 22/12/2026.

**Testes**

| Item | Situação |
|---|---|
| **Estático que parou sem escrever** | Uma de cinco execuções parou em 2 turnos, sem arquivo e sem mensagem que explique. Não se repetiu em quatro execuções seguintes. Se voltar, rodar com `--keep-temp` para ler o que aconteceu |
| **"Toda trilha executa" na dinâmica** | O critério que cobria isso reprovava um arquivo sabidamente correto e saiu da suíte. Hoje um caminho que termina só com texto, sem chamar o transbordo, não tem verificação automática |
| **Critérios que não distinguem versões** | "Observações citada uma vez" e "sentinelas no enum" passam também na versão anterior das skills |

**Depende de algo de fora**

| Item | Situação |
|---|---|
| **Teste no modelo real** | Toda validação mede se o Claude segue a skill, não como o `gpt-5.4-nano` se comporta com o agente gerado. As conversas simuladas aproximam com um Claude pequeno, mas não substituem. Precisa de uma chave da API da OpenAI |
| **Troca para o `gpt-6-luna`** | O `gpt-5.4-nano` sai da API em 01/04/2027. A troca depende do teste no modelo real e de o Luna estar disponível na plataforma |
| **Primeiro cliente Animati** | Agente escrito. A gravação, o anexo e o preparo ainda não foram testados direto no sistema da clínica, e o anexo depende de a gravação devolver o código que a busca de agendamento pede. Até esse teste, o anexo sai com status de falha e a atendente é avisada |
| **Uso completo no Antigravity** | O plugin instala com as 7 skills. O aviso de texto cortado foi testado só com o Claude, reproduzindo o corte: a cota do `agy` acabou antes do teste nele |
| **Qualidade com outros modelos** | Uma criação e oito conversas no Gemini seguiram as regras (12/2026). No opencode foi testado o carregamento, não a configuração gerada |
| **Separador do enum na tela** | O dicionário escreve os valores de enum separados por vírgula. Falta confirmar que é assim que o campo `Valor (Regex \| Enum)` da plataforma os lê |
