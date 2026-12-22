# Invariantes do Auto Agendamento Clinux

Regras que valem para **qualquer** cliente Clinux, cada uma com o motivo. O motivo não é enfeite: regra sem
motivo é regra que a próxima revisão "simplifica" e reintroduz o defeito que ela existia para evitar. Todas
saíram de defeito observado em produção ou de auditoria.

**Nenhuma convenção do projeto é citada aqui por número.** Onde esta categoria diverge do Pré Agendamento, a
convenção divergente vem enunciada por extenso antes de ser negada. Uma exceção a uma regra que o leitor não
consegue ler é convite a reintroduzir exatamente o defeito que ela evitava — e este arquivo viaja no plugin,
para workspaces onde o documento de convenções não existe.

## O modelo alvo

O agente gerado roda em **`gpt-5.4-nano`**. A plataforma não expõe `reasoning_effort`: vale o default do
modelo, que no nano é `none`. Aqui isso pesa mais do que no Pré Agendamento, por dois motivos:

- **O sempre-ativo é o dobro por função** (*Objetivo* **e** *Condições de execução*), então cada palavra
  duplicada entre o prompt e um campo de função é paga duas vezes por turno.
- **O canal de erro do Clinux é o retorno vazio.** Quatro causas distintas — sem vaga, item não liberado para
  web, parâmetro malformado, parâmetro inexistente — chegam ao modelo como o mesmo símbolo. A desambiguação
  fica inteiramente por conta de regra escrita, que é o que um modelo pequeno faz pior quando a regra falta.

Consequência prática: **toda borda escrita, saída fechada sempre que couber, e nenhuma regra em dois lugares.**

**Formato: markdown, nunca XML.** Para o nano a documentação **não prescreve formato de prompt** — o
que ela exige é *ter* estrutura. Markdown entrega isso mais barato: trocar headers por tags XML custa
cerca de **+5% do campo**, sem ganho documentado, e aqui esse custo é pago em dobro pelos dois campos
por função. Os blocos XML dos exemplos da documentação são orquestração multi-etapa do modelo frontier.

**Se o modelo mudar, revise esta seção antes de tudo.**

**Prazo:** o `gpt-5.4-nano` sai da API em 01/04/2027, e o substituto indicado é o `gpt-6-luna`, cujo
default de `reasoning_effort` é `medium`. A premissa de `none` não se transfere sozinha: confirme-a no
modelo novo antes de reaproveitar estas escolhas.

---

## 1. Nome de variável é proibido mudar

Os nomes (`EMPRESA_ID`, `PLANO_ID`, `CPF_DIGITADO`, `PROCEDIMENTOS_GRUPO_ID`…) **são** os nomes dos
parâmetros nos endpoints do Clinux. Não há camada de tradução: o que está no registro é o que vai na
requisição.

**Por que importa:** renomear — inclusive para o padrão `__IA_CAMPO__` usado no Pré
Agendamento — quebra a chamada **em silêncio**. Parâmetro que o Clinux não reconhece não gera erro: devolve
**vazio**, e o agente reporta vazio ao paciente como se não houvesse resultado.

**O nome é da instalação, não do sistema.** Dois clientes no mesmo Clinux usaram nomes diferentes para o
mesmo parâmetro: a unidade era `EMPRESA_ID` num e `UNIDADE_ID` no outro; o grupo de exames,
`PROCEDIMENTOS_GRUPO_ID` e `PROCEDIMENTO_GRUPO_ID`; e, no mesmo cliente, a busca de exame recebia
`EXAME_DIGITADO` e a de consulta `PROCEDIMENTO_DIGITADO`. A fonte do nome é a URL do endpoint do cliente,
nunca o modelo desta skill nem outro cliente — copiar a tabela de variáveis de outra instalação produz exatamente o parâmetro
não reconhecido que volta vazio.

A convenção de nomenclatura de variável do Pré Agendamento — *toda variável de contexto segue o padrão
`__IA_CAMPO__`* — **não se aplica** a esta categoria. Aqui o nome da variável é o contrato com o endpoint, e
não é nosso para escolher. Só nome de **função** entra em discussão de renomeação.

**Apagar tem o mesmo risco.** Variável fora de uso no prompt fica declarada e intacta: pode estar ligada a um
nó de fluxo estático ou a uma campanha, e variável sem uso **não custa token** — não entra no sempre-ativo.

**Interpolação:** `__NOME_DA_VARIAVEL__`, dois underscores de cada lado, nos campos de prompt e no
`clienteinfo.json`. Diferente do Pré Agendamento, aqui os underscores são **sintaxe**, não parte do nome. Não
tente deduzir isso do Pré Agendamento: lá o nome já contém os underscores, então as duas leituras produzem a
mesma string e nada distingue uma da outra.

---

## 2. Índice de função é registro, não endpoint

A plataforma registra funções por **índice**. O índice é o identificador do registro; o endpoint do Clinux é
o que está por trás dele. Os dois são independentes:

- O **mesmo endpoint** pode ser registrado sob **vários índices**.
- **Índices diferentes** podem apontar para **endpoints diferentes**.

Duas consequências que mudam o desenho:

**Cada fila de transbordo é uma função própria.** Não existe parâmetro `fila_atendimento` — a fila vai **no
nome da função**. Cliente com três filas tem três funções de transbordo. É o mesmo padrão dos agentes de Pré
Agendamento deste workspace (`set_transbordo_agendamento`, `set_transbordo_geral`).

**Consequência que importa mais que o registro:** com mais de uma fila, o prompt precisa do **gatilho de
cada uma** — qual situação leva a qual fila. Duas portas sem critério de escolha é pior que uma porta: o
agente escolhe por conta e o atendimento cai na fila errada, em silêncio.

**A trilha de consulta tem índices próprios.** Escopo com consulta não reaproveita os índices de exame:
ganha os seus. Cada um pode reusar o endpoint da trilha de exames ou apontar para outro — é decisão do
cliente, perguntada função a função, nunca deduzida.

**Sem endpoint de consulta, não há trilha de consulta.** O modelo traz as etapas (especialidade, preço, médico,
horário, gravação), mas cada uma só entra com a função que a sustenta. Faltando, consulta é repasse.

---

## 3. Retorno vazio não é falha, e não é negação

Três estados distintos, três tratamentos:

| Estado | Tratamento |
| --- | --- |
| **Não respondeu** (erro/timeout) | Retry silencioso 1× no mesmo turno → mensagem de instabilidade, continuar sem transbordar → transbordo só na **3ª** falha da mesma operação. **Exceto a gravação**, que nunca é refeita, e as funções chamadas depois dela, que têm regra própria (ver invariante 15). |
| **Respondeu com 0 itens** | **Não é erro.** Seguir o tratamento de vazio da etapa. |
| **Respondeu com N itens** | Ver *Regra Geral de Retorno de Função*. |

**Por que vazio nunca autoriza dizer "a clínica não realiza":** no Clinux, item que não está **liberado para
agendamento web** simplesmente não retorna. Vazio significa "não veio liberado", não "não existe". Negar com
base nele produz recusa errada e faz o paciente desistir de um atendimento que a clínica presta.

A **única** autorização para negar é uma lista nominal de exclusão no prompt, informada pelo cliente.

---

## 4. Regra Geral de Retorno de Função — declarada uma vez

Vale para unidade, plano, exame e horário. **Nenhuma etapa tem tratamento próprio** — foi a duplicação por
função que produziu o defeito mais visível em produção.

| Retorno | Comportamento |
| --- | --- |
| **1 item, sem busca por texto** (a clínica tem uma unidade só) | Não há escolha a fazer: informar e **emendar a próxima pergunta na mesma mensagem**. Proibido numerar, proibido perguntar "qual você prefere?", proibido pedir OK. |
| **1 item, exato** (o nome retornado é o que o paciente pediu) | Informar pelo nome e pedir **só a confirmação**. Proibido numerar. |
| **1 item, apenas aproximado** (a busca não achou o pedido, mas trouxe algo parecido) | Dizer que é aproximado, com todas as letras: *"Não encontrei exatamente [X], mas encontrei [Y]. É esse mesmo?"*. Nunca apresentar o aproximado como se fosse o pedido. |
| **2 ou mais** | Lista numerada, uma por linha, com todos os itens devolvidos. |
| **0 itens** | Ver *Retorno vazio não é falha, e não é negação*. |
| **Item já informado pelo paciente**, retorno com 1 correspondente | Não perguntar de novo. |
| **Paciente rejeita o aproximado, ou repete o mesmo termo** | Não repetir a busca nem oferecer outro aproximado. Oferta de Atendente: perguntar se ele quer um atendente humano para verificar melhor; com o sim, transbordo. |

**Por que numerar um item é errado:** numerar uma lista de um item e perguntar a preferência quando não há
alternativa é a inconsistência que os clientes reportam. Vem de escrever "1 ou mais itens → apresente
numerado" num manual e "confirme o item" no fluxo — duas instruções para o mesmo passo.

**Por que todos os itens:** o teto de 5 com paginação usava o rótulo "Outras opções", o mesmo do item que a
plataforma põe na lista e que nunca se mostra — duas regras opostas para a mesma palavra. No Animati, cortar a
lista já tinha escondido do paciente a opção que ele procurava.

**Por que separar exato de aproximado:** a tolerância fuzzy da busca devolve o vizinho mais próximo mesmo
quando não achou o pedido. Apresentá-lo como *"Localizei [Y]"* faz o paciente aceitar um exame que não é o
dele — e o agendamento sai errado. E sem uma saída definida para a rejeição, o agente reincide na mesma
busca: é a **persistência** que os clientes reclamam. A saída é o atendente humano, não mais uma tentativa.

**Oferta de Atendente, um protocolo só:** parecido rejeitado, preço recusado, item não localizado e falta de horário
terminam na mesma pergunta. Com o "não", o agente pergunta se pode ajudar com outro agendamento; sem outro, vale o
fim da conversa (transbordo se há pendência). Sem o "não" escrito, o modelo improvisa o desfecho: em simulação,
as cinco conversas ofereceram algo que não estava no texto.

---

## 5. Parâmetro malformado se disfarça de indisponibilidade

Sem camada de validação de schema, valor no formato errado **não** volta como erro: o endpoint responde
**vazio**. E vazio o agente lê, por regra, como "não há resultado" — então um bug de parâmetro vira
"não há vaga", indistinguível de agenda cheia para o paciente e para quem analisa a conversa depois.

Consequências:
- **Formato é regra, e é por endpoint — não deduzir.** O formato exato que cada parâmetro exige (datas,
  sexo) é o que aquele endpoint espera; assumir é o caminho direto para o vazio silencioso acima. Num
  cliente Clinux medido, a data é `DD/MM/AAAA` no chat **e** no envio (sem conversão) — mas isso se confirma contra o
  registro da plataforma ou uma requisição real, não se herda. Numa revisão, `AAAA-MM-DD` entrou por
  suposição e teria feito toda busca de horário voltar vazia.
- **Nenhum valor de reserva em campo obrigatório.** Não existem as sentinelas `"Não Informado"` /
  `"Não coletado"` do Pré Agendamento. Faltando o dado real, o agente **retém a chamada** e pergunta. Identificador que vem de um retorno não se
  pergunta (invariante 18).
- **O único teste que separa as duas causas** é informar uma data com vaga **já conferida no Clinux**. Se o
  agente disser que não há vaga num dia que a agenda tem, é formato de parâmetro. Esse teste não se
  improvisa: exige conferir a agenda antes.

---

## 6. A data é piso, não dia exato

A consulta de disponibilidade retorna o que há **a partir** da data informada, podendo incluir dias
posteriores.

- Dizer sempre *"a partir de [data]"*, nunca *"no dia [data]"* — afirmar que não há vaga num dia específico é
  dado que a função não devolveu.
- **Vazio → refazer uma vez sem janela de horário**, mesma data-piso. Cobre o turno oposto e qualquer hora de
  uma vez, numa chamada em vez de duas.
- **Ler a URL antes de escrever a etapa.** Já houve endpoint de disponibilidade sem parâmetro de data (busca
  N dias a partir de hoje) e sem hora inicial (só `horaFinal`). O que não está na URL não se envia: sem hora
  inicial, "tarde" vai sem limite e o agente apresenta só as opções a partir do corte de turno.
- **Ainda vazio → não oferecer data posterior.** Sendo piso, nada depois dela tem vaga também: a pergunta
  oferece ao paciente uma escolha que não existe. Dizer que não há agenda e oferecer o atendente. Data **anterior** só se ele propuser.
- **Data parcial ou relativa ("dia 5", "amanhã"):** pedir a data completa; sem ela na segunda resposta, buscar sem
  data. A plataforma não informa a data de hoje, e a data proposta pelo modelo sairia de um calendário que ele supõe.

---

## 7. Um exame por chamada — vários exames em sequência

A consulta de disponibilidade agenda **um procedimento por vez**: `PROCEDIMENTOS_GRUPO_ID` carrega um único
ID, e cada ID de agenda retornado é uma opção de horário para aquele exame. O endpoint **não** combina vários
exames num mesmo horário.

**Por que:** a disponibilidade combinada é limitação do endpoint Clinux (confirmado num cliente em 08/2026).
A versão antiga desta regra mandava concatenar todos os IDs numa chamada e tratar o retorno como "um conjunto
que atende todos os exames juntos" — isso não funciona e foi removido.

**Vários exames → loop, não concatenação.** Paciente que pede dois exames: agendar o primeiro inteiro (busca
→ preço → disponibilidade → resumo e pedido → grava → anexo → preparo → tag → confirmação) e **depois** oferecer o próximo, reiniciando na etapa de
exame. Consequência inerente e esperada: cada exame é um agendamento separado e **pode cair em dia
diferente** — não há como garantir os dois no mesmo horário. Unidade e plano já definidos podem ser
reaproveitados no loop sem reperguntar.

> **Confirmar por cliente.** Se um futuro cliente Clinux tiver um endpoint que aceite disponibilidade
> combinada, esta regra muda para ele. Perguntar — não assumir nem o um-por-vez nem o combinado.
>
> **Com disponibilidade combinada** (IDs separados por vírgula, cada opção de horário trazendo um ID de agenda
> por exame, na mesma ordem), o **preço** continua item a item: o endpoint de preço recebe um ID. Ordem:
> busca do exame → preço → aceite → próximo exame, e a lista de IDs só é montada depois do último aceite.
> Montar a lista antes faz o preço receber a lista, voltar vazio e o particular seguir sem ver valor. O
> formato combinado é o primeiro teste da homologação — um cliente o abandonou por limitação do endpoint.

---

## 8. Ação, não mensagem

Recebido o aceite do resumo, **executar** a gravação naquele turno. Com pedido médico obrigatório, o aceite é
a foto ou o PDF do pedido (invariante 16).

**Por que é a falha mais grave do fluxo:** anunciar o agendamento sem executar a chamada faz o paciente sair
da conversa acreditando que tem um horário reservado que não existe — e a vaga segue aberta para outra
pessoa. Só aparece no dia, no balcão.

A mensagem de sucesso vem **depois** do retorno, com os dados que a função devolveu. E dois turnos são
obrigatórios entre escolher o horário e gravar: resumo → aceite → gravação.

---

## 9. Identificação: o telefone já vem da plataforma

O contato é injetado. O agente **nunca** pede número de telefone, e o **único** número que o paciente digita
no fluxo é o CPF.

Ordem: busca silenciosa pelo contato no turno da saudação → CPF (só se a busca não resolver) → cadastro (só
se o CPF também não resolver).

**Por que a ordem importa:** ofertar cadastro antes de tentar o CPF cria cadastro duplicado para paciente que
existe com outro telefone.

**Não classificar dígitos.** Regra do tipo "11 dígitos = CPF, 10 = telefone" está errada: celular brasileiro
com DDD tem 11 dígitos. Como o agente nunca pede telefone, a classificação não precisa existir — e sem ela o
defeito não existe.

**CPF digitado não se confirma.** Chamar direto; a confirmação é o **nome retornado** na resposta. CPF lido de
**imagem** é exceção e entra em confirmação consolidada: OCR troca dígito, digitação não.

---

## 10. Ler o contexto de entrada, e ler não dispensa validar

Pacientes abrem direto ao ponto ou enviando a foto do pedido médico. Varrer **texto e imagem** a cada
mensagem, apresentar **uma** confirmação consolidada, atrelar as variáveis só com o aceite.

- **Ler economiza a pergunta, nunca a chamada.** O que foi extraído ainda passa pela função da etapa —
  constar no pedido médico não significa que a clínica realize o exame.
- **Pedido lido antes do resumo serve para o exame, não para gravar.** Com pedido obrigatório, o arquivo que
  vale para a gravação e o anexo é o que chega em resposta ao resumo (invariante 16).
- **Confirmar para quem é o exame.** O pedido pode ser de outra pessoa; nunca assumir o dono do número.
- **Ler o pedido não autoriza opinar sobre ele.** Lido apenas para extrair identificação e nome do exame.
  Proibido comentar, interpretar ou mencionar hipótese diagnóstica, CID, histórico ou medicação. Sem essa
  regra, dar visão ao agente abre caminho para aconselhamento médico.
- **Quando não entender, perguntar com exatidão — não supor.** Mensagem ambígua, que mistura assuntos ou
  não mapeia com segurança no fluxo: fazer **uma** pergunta específica sobre o ponto em dúvida, em vez de
  escolher uma interpretação e seguir. A pergunta direcionada ("é o exame X ou uma dúvida sobre ele?") é
  sempre melhor que a genérica "como posso ajudar?", que devolve o trabalho ao paciente. Supor a intenção é
  a mesma classe de erro que supor um dado — só que mais silenciosa, porque não deixa campo vazio.

---

## 11. Custo: o sempre-ativo são 4 campos + 2 por função

A plataforma reenvia a cada turno os 4 campos de prompt **e** os dois campos de cada função — *Objetivo da
função* e *Condições de execução*. **Vale igual no Pré Agendamento**, onde as mesmas duas seções aparecem
como §1 e §2 do manual: a crença de que a §2 era documentação fora do alcance do modelo era falsa, e foi
corrigida nas skills de criação e na de auditoria.

**Consequência:** a convenção do projeto limita a **descrição da função a 950 caracteres** — o que cobre só
o *Objetivo*, que é a menor metade. Numa medição real, o *Objetivo* das 12 funções somou 508 tokens e as
*Condições*, 2.303: o teto de 950 caracteres governa menos de um quinto do custo por função. A *Condições*
não tem teto duro, mas entra na medição do sempre-ativo.

**Onde cada regra mora, para não pagar duas vezes:**

| Conteúdo | Lugar |
| --- | --- |
| Ordem do fluxo, travas, tratamento de retorno, política de falha, mensagens-modelo | **Diretrizes de atendimento**, uma vez |
| Trava daquela chamada, parâmetros e formato, a proibição própria daquela função | **Condições de execução** da função |
| Racional, justificativa, "por que esta regra existe" | **Relatório**, nunca no prompt |

Replicar o detalhe operacional por função inflou o sempre-ativo em **67%** na primeira tentativa da
referência. Não repetir `FUNÇÃO: nome` no topo do campo: a plataforma já sabe de qual função ele é.

**Menor pela forma, nunca pela regra.** Regra explícita custa mais que dado, e prompt menor por regra cortada
é prompt incompleto. Mas a mesma regra escrita duas vezes — na tabela de etapas e numa seção por etapa — é paga
duas vezes por turno. No esqueleto curto das Diretrizes, num agente Animati da mesma plataforma, o fluxo de exame com cadastro,
anexo e preparo coube em ~3,2 mil tokens de Diretrizes, contra ~5,8 e ~6,7 mil em dois agentes no formato
longo, com o mesmo comportamento em teste na plataforma (12/2026). O `modelo-agente.md` preenchido com exame, consulta,
pedido, preparo e tag fica perto de 3,8 mil.

---

## 12. Preparo do exame: o agente envia o que a função devolveu

O clinux-genesis tem função de preparo por atendimento (`clinuxUtil/tomadaDecisao/preparo/?atendimentos=
__ATENDIMENTO_ID__`, em PDF). Havendo ela na relação, o agente a chama **sozinho**, no turno da gravação, depois
do anexo e antes da confirmação (invariante 15), e envia **exatamente** o que ela devolveu:

| Retorno da função de preparo | O que o paciente recebe |
| --- | --- |
| Texto | O texto devolvido, literal, na confirmação |
| Link de PDF | O link, como veio, na linha Preparo da confirmação |
| Exame sem preparo (o valor do contrato) | Frase fixa: *"este exame não tem preparo cadastrado."* |
| Erro ou sem resposta, depois de 1 nova tentativa | Frase fixa: *"a equipe vai enviar o preparo por aqui."* — o preparo fica pendente |

A dúvida do paciente ("precisa de jejum?") tem linha própria em Bordas, com três destinos: exame sendo agendado, a
frase fixa, e a etapa segue; já confirmado na conversa, a linha Preparo repetida, também com frase fixa; marcado antes,
repasse. E Segurança diz que preparo não é pergunta de saúde. Em simulação, sem a linha, o agente respondeu de memória "jejum de 6 a 8 horas" em 2 de 10 conversas de exame já
marcado, e com o preparo fora do agente 3 de 10 transferiram no meio do agendamento. Com ela, nenhuma. Sem o caso do
já confirmado, 4 de 10 mandaram para a equipe quem tinha acabado de receber o link.

**Por que o link vai dentro da confirmação:** a plataforma envia uma mensagem por turno. Num agente da mesma
plataforma, o link anunciado para a mensagem seguinte só saiu quando o paciente pediu (12/2026).

**Por quê:** preparo errado faz o paciente perder o exame. Proibido redigir, deduzir, resumir ou repetir de
memória orientação de jejum, medicação ou bexiga cheia. O contrato do retorno (campo do texto ou do link, valor
de exame sem preparo) é pergunta da ficha: sem ele, a linha da tabela é chute. Até 12/2026 o preparo era fora
de escopo por padrão no Clinux e etapa do agente no Animati; as duas categorias foram alinhadas pelo Animati.

---

## 13. Card do atendente: o mínimo para entender e continuar

`clienteinfo.json` serve o transbordo: o agente não conseguiu agendar, ou gravou e ficou pedido ou preparo
pendente (invariante 15). Levar só o que o atendente precisa para retomar de onde o paciente parou.

**Critérios de corte, com o motivo:**

- **Sem ID interno.** O atendente localiza o paciente pelo CPF, não por código.
- **Sem campo estruturalmente vazio no cenário do card.** O número do agendamento é o exemplo: sem agendamento ele
  não existe, e no transbordo por pendência ele vai no `RESUMO` — não ganha campo.
- **Sem anexo.** Quando o paciente envia, o arquivo já está visível na conversa.
- **O par digitado + localizado:** manter o **digitado**. No caso de falha mais comum — convênio não
  localizado — o campo localizado volta vazio, e é o digitado que carrega o que o paciente disse.
- **CPF completo, e só no card.** É por ele que o atendente acha o paciente, e o documento já está no histórico da
  plataforma, sob consentimento obtido a montante. Na conversa, o CPF repetido ao paciente aparece só com os 5 últimos
  dígitos (Dados e Limites, no modelo).
- **`RESUMO` é obrigatório antes de todo transbordo** e é o título do card. Sem ele o atendente recebe um
  cartão sem contexto justamente no atendimento que já falhou.

Estar declarada no registro de variáveis **não** significa entrar no card.

---

## 14. Consentimento LGPD: a montante

O consentimento é obtido **antes** do agente. O agente não tem, e não deve ganhar, etapa de consentimento — a
convenção do projeto de **exigir consentimento antes do primeiro dado pessoal** não se aplica a esta
categoria, porque ele já foi obtido a montante. Confirmar por cliente, mas não reintroduzir por herança
do Pré Agendamento.

---

## 15. Retorno da gravação: decidir pelo campo de resultado, nunca pelo `valor`

A função de gravação devolve um **resultado**, não itens, e fica **fora** da Regra Geral de Retorno de
Função. Contrato de referência (confirmar o do cliente — é bloqueante):

```
{"valor": 1, "variaveis": {"agendamento_resultado": "SUCESSO", "atendimento_id": "<número>"}}
{"valor": 0, "variaveis": {"agendamento_resultado": "FALHA - HORARIO OCUPADO"}}
{"valor": 0, "variaveis": {"agendamento_resultado": "FALHA"}}
```

Declarar no prompt uma **Tabela de Retorno da Gravação**, uma vez, em Diretrizes de atendimento; o manual
da função só lista os valores e aponta para ela pelo nome:

| Resultado | Fazer | Proibido |
| --- | --- | --- |
| `SUCESSO` | número = `atendimento_id` → no mesmo turno, sem esperar o paciente: anexar o pedido → buscar o preparo → tag → confirmação com número, exame, data, hora, unidade e preparo, já com *"Quer agendar mais algum exame?"*, a última mensagem do turno | transbordar neste turno; gravar de novo o mesmo exame |
| `FALHA - HORARIO OCUPADO` | informar e perguntar: outro horário ou atendente? Outro → nova consulta de disponibilidade com os mesmos critérios, nova escolha, novo resumo. Atendente → transbordo | repetir o mesmo horário; transbordar sem perguntar; tag |
| `FALHA` | oferecer nova tentativa (com aceite) ou atendente; 3ª seguida → transbordo | tag |
| Sem resposta | informar instabilidade sem confirmar nem negar, transbordar pedindo para conferir se gravou | refazer a chamada, inclusive em silêncio |

**Por quê:**
- `valor` é numérico; mandar o modelo procurar "SUCESSO" no `valor` fez agendamento concluído ser lido
  como falha e transbordar. E `valor: 0` colide com "0 itens não é erro".
- **O número da falha muda de uma função para outra.** Na gravação do contrato de referência é `0`; na do Animati, e
  no anexo e no preparo, já veio `-1`. Confirmar o de cada função e escrever o valor de **sucesso**: o resto é falha.
- `FALHA - HORARIO OCUPADO` começa com "FALHA": comparar na ordem da tabela, ignorando acento e caixa.
- Gravação é a única chamada **não idempotente**: fica fora do retry silencioso da Regra de Falha Técnica.
  Repetir após timeout devolve "horário ocupado" contra o próprio paciente, ou grava em dobro.
- A tag vem antes da confirmação. A plataforma envia uma mensagem por turno, e a confirmação tem de ser a última
  coisa que o agente escreve; com a tag depois, o modelo ainda podia escrever de novo depois dela. Falha na tag:
  refazer 1× em silêncio; persistindo, seguir sem nada ao paciente, e não é pendência.
- O anexo usa o `atendimento_id` que **esta** gravação devolveu, repassado pelo agente, nunca um valor de turno
  anterior. Num agente da mesma plataforma, o código mandado à função seguinte foi um valor que o agente pôs nas
  variáveis turnos antes, e o retorno era o atendimento de outro paciente.
- Falha do anexo é todo retorno que não seja o de sucesso do contrato, inclusive `valor` 0. Pela Regra Geral de
  Retorno, `valor` 0 "não é erro": sem o valor de sucesso escrito, em simulação o agente leu assim o anexo que não
  entrou, e em 9 de 20 conversas o pedido se perdeu sem ninguém ser avisado. Com ele escrito, em nenhuma de 20.
- Falha no anexo ou no preparo **não** desfaz o agendamento nem para a sequência: refazer 1× em silêncio;
  persistindo, a etapa fica **pendente**, o preparo é buscado mesmo com o anexo falho, e a confirmação sai
  igual, com a pergunta do loop. Ao paciente, nada sobre anexo. Quando o paciente não quer mais nada e há
  pendência em algum exame, o fim é o **transbordo**, no lugar do encerramento, com os números e o que ficou
  pendente no `RESUMO`: é por ele que a equipe sabe que precisa anexar ou enviar. Manuais do anexo, do preparo,
  da tag, do encerramento e do transbordo têm de dizer o mesmo — na referência três deles divergiam.
- *Motivo da mudança (12/2026):* antes, anexo falho transbordava na hora, sem oferecer outro exame, e o
  Animati fazia o contrário. Alinhado ao Animati: o paciente termina o que veio fazer, e a pendência chega à
  equipe no fim.

---

## 16. Pedido médico: a foto confirma o resumo e vai direto ao anexo

**Quem anexa é o agente.** A função de sinergia guarda os dados do endpoint, e cada variável da URL vem de um lugar:
`ATENDIMENTO_ID`, do agente, por parâmetro da função dele; o arquivo, da plataforma. Ligada ao agente, ela devolve o
resultado à conversa. Nos primeiros clientes Clinux, quem anexava e enviava o preparo era o fluxo da plataforma, depois
que o agente saía: nada voltava. O agente não sabia se o pedido entrou, não tinha o preparo para pôr na confirmação e
não podia perguntar por outro exame, porque a etapa de fora só começa quando a conversa dele acaba. Mantido fora por
decisão do cliente, o texto pronto está no Passo 1 da skill. Ele nasceu de medição: escrita por quem criou o agente, a
passagem da conversa falhou em 3 de 5 conversas com dois exames; com o texto pronto, em nenhuma de 35, dez
delas com dois exames.

O pedido chega como imagem ou PDF. O modelo recebe **a imagem**, não o endereço dela: o agente não consegue
preencher `ARQUIVO_PEDIDO` (ou o equivalente do cliente) com o link, e um marcador como `recebido` chega ao
endpoint como lixo. Quem leva o link é a plataforma: na URL do anexo, o token do arquivo passa a ser
`__MENSAGEM_CLIENTE__`, a última mensagem do paciente, que no turno em que o arquivo chega é o link dele. A
chave da URL não muda, e a variável `ARQUIVO_PEDIDO` fica declarada (invariante 1); a troca do token é ação de
plataforma, no relatório.

`__MENSAGEM_CLIENTE__` só traz o link naquele turno. Por isso, com pedido obrigatório, a gravação e o anexo
acontecem **no turno em que o arquivo chega**:

- O pedido é pedido no resumo, não numa etapa anterior: *"Para confirmar, envie a foto ou o PDF do pedido
  médico deste exame."* O arquivo é o aceite.
- No turno do arquivo, a resposta é a chamada da gravação: sem descrever o pedido nem perguntar se está correto.
  Mesmo exame = mesmo tipo de exame e mesma parte do corpo, em qualquer grafia.
- Aceite em texto não grava, nem depois de a foto ter chegado: pedir a foto ou o PDF.
- Pedido enviado antes do resumo serve para ler o exame; no resumo, pedir que venha de novo. O mesmo vale para
  cada exame do loop.
- Imagem que não é pedido, ilegível ou de outro exame: não grava.
- Sem foto ou PDF na mensagem do turno, o anexo não é chamado e o pedido fica pendente
  (invariante 15).
- Pedido dispensado pela plataforma, ou não obrigatório por decisão do cliente: aceite em texto grava, e não
  há anexo.

Paciente que já na primeira mensagem diz não ter o pedido é repasse, só com o nome, sem percorrer as etapas:
a regra mora na classificação da demanda, porque só na tabela do resumo ele faria o fluxo inteiro para ouvir no fim
que não pode agendar.

*Motivo:* medido em 12/2026 num agente da mesma plataforma e da mesma função de sinergia. Com o link como
parâmetro, o agente nunca o preencheu e a gravação travou. Com aceite em texto, o anexo rodaria no turno do
"sim" e mandaria "sim" como arquivo. E, com a foto já pedida como confirmação, o agente descreveu o pedido,
perguntou se estava correto e gravou no "sim" seguinte — daí a linha do turno do arquivo, escrita com todas as
letras. Uma versão anterior pedia o pedido na etapa do exame e mandava copiar o link de
`MENSAGEM_CLIENTE` para `ARQUIVO_PEDIDO`: o mesmo defeito.

---

## 17. Retorno envelopado em `RESPONSE_*`: contar os itens, nunca o `valor`

Cada endpoint devolve dentro de uma variável própria (`RESPONSE_UNIDADES`, `RESPONSE_PLANOS`…), no formato
`{"valor": N, "variaveis": {"variaveis_json": "[...]", ...}}`. Os itens estão em `variaveis_json`, cada um
com `valor` (rótulo) e `variaveis` (campos). O manual de cada função diz em qual `RESPONSE_*` ler.

**Por quê:**
- O `valor` de fora **não** é a quantidade: num retorno real de unidades ele valia `2` com três unidades
  listadas. Contar por ele quebra a Regra Geral de Retorno — o caso de um item vira lista, ou o contrário.
- A plataforma inclui um item *"Outras opções"* na própria lista. Ele não é resultado, nunca é mostrado e não
  entra na contagem; contado, uma unidade única vira escolha entre duas.
- Sem dizer onde ler, o modelo olha o objeto externo, que nunca está vazio — e o retorno vazio, canal único de
  erro do Clinux, deixa de ser reconhecido.

---

## 18. Pré-requisitos por função: a trava fica na própria função

Toda função que consulta ou grava abre as *Condições de execução* com uma linha só:

```
Pré-requisitos: EMPRESA_ID, PLANO_ID, PROCEDIMENTOS_GRUPO_ID. Faltando qualquer um, não chamar: perguntar.
```

Quando o que falta é identificador que vem de um retorno, no lugar de *perguntar* vai *chamar antes a função da
etapa que o devolve*, como na Regra Crítica 1: o paciente não sabe o código, e o modelo que o pergunta acaba
mandando o nome ou o CPF no lugar dele.

A lista é a dos `__VARIAVEL__` obrigatórios da URL que o agente preenche, sem as globais nem o arquivo do pedido; os
opcionais vão numa linha própria. No cadastro da função, os da lista são marcados como obrigatórios.

**Só dados, nunca fluxo.** A ordem das etapas continua nas Diretrizes de atendimento, declarada uma vez
(invariante 11): replicar detalhe operacional por função já inflou o sempre-ativo em 67%.

**Por quê:** a regra de reter a chamada estava escrita só nas Diretrizes, longe do ponto em que o modelo
decide chamar. A linha de pré-requisitos põe a trava no campo que ele lê nessa hora, e o cadastro com os
parâmetros obrigatórios a reforça por estrutura, sem depender de o modelo obedecer. Parâmetro que falta
não volta como erro no Clinux — volta vazio (invariante 5) —, então a trava antes da chamada é a única.
