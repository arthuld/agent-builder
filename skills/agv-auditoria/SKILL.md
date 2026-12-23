---
name: agv-auditoria
description: Use somente quando o usuário pedir explicitamente a auditoria ou revisão de um agente virtual já criado, nomeando o cliente. Propõe um plano de correção e não aplica alterações. Não usar para criar agente novo.
argument-hint: "[cliente]"
arguments: [cliente]
disable-model-invocation: true
allowed-tools: Read, Grep, Glob, Bash
metadata:
  version: "4.3.0"
---

# Auditar Agente Virtual

> **Fora do Claude Code:** se o nome do cliente aparecer abaixo como variável não preenchida, use o que veio no pedido.
> Se este texto termina num aviso de corte (*truncated*), a sua **primeira ação** é abrir este `SKILL.md` e ler da
> linha do corte até o fim, antes de qualquer busca ou pergunta: as regras que faltam estão lá.

Audita a configuração de `$ARGUMENTS` em cinco dimensões — **Fluxo · Lógica · Segurança · Conduta ·
Eficiência** — e entrega um plano de correção aprovável. **Diagnostica e propõe; não altera nenhum arquivo do
cliente.**

Todos os critérios estão aqui. Não consulte convenções externas nem outro cliente; se uma convenção externa
contradisser este arquivo, pare e diga qual é a divergência.

## O que muda o julgamento

**Modelo alvo: `gpt-5.4-nano`.** A plataforma não expõe `reasoning_effort`: vale o default do modelo, `none`.
Ele sai da API em 01/04/2027, e o substituto (`gpt-6-luna`) tem default `medium`: mudando o modelo, revise esta
seção antes de auditar. Consequências:

- **Borda não escrita é comportamento inventado**: o modelo pequeno não infere o passo que falta. É defeito.
- **Saída fechada é controle**: enum, texto literal e tabela de decisão são as únicas restrições que não
  dependem de o modelo obedecer. Afrouxar uma delas é defeito.
- **Redundância que fecha uma borda não é excesso.**

**O que chega ao modelo:**

| Artefato | Chega |
| --- | --- |
| 4 seções do `config/agente.md`; §1 (*Objetivo da Função*) e §2 (*Condições de Execução*) de cada manual; schema da função | **em todo turno** |
| JSON de `ferramentas/dados/` | só no turno da chamada |
| `config/clienteinfo.json` (tela da atendente), `origem/`, `relatorios/` | nunca |

---

## Passo 1 — Localizar, ler tudo e medir

A pasta do cliente é a que tem o nome dado e contém `config/agente.md`. Mais de uma: pergunte qual. Nenhuma:
diga isso e pare.

Leia `config/agente.md`, `config/variaveis.md`, `config/clienteinfo.json`, todos os `ferramentas/manuais/*.md`
e, existindo, todos os `ferramentas/dados/*.json` e `ferramentas/endpoints/*.json`. Metade dos defeitos é
contradição **entre** arquivos.

Rode `python verificar.py <pasta do cliente>` (o script está na pasta deste `SKILL.md`). Ele confere os itens
abaixo e mede o sempre-ativo. `FALHA` é achado; `INFO` você confere à mão. **Sem terminal, confira você cada
linha desta tabela**, e escreva *não medido* no lugar dos tokens, nunca uma estimativa.

| Item mecânico | Violação |
| --- | --- |
| Prompt | Número de seções `##` diferente de 4. No prompt **e nos manuais**: caminho de arquivo ou `§N`; tag XML (custa mais e a plataforma já separa os campos) |
| Negrito | Instrução que ensina `**texto**`: o WhatsApp só lê `*texto*`. No card, `**` é correto |
| Despedida ou aviso de transferência, no prompt e nos manuais | Quem envia é a plataforma: "vou transferir você", "um atendente dará continuidade", "a equipe entrará em contato". O texto que escreve promete atendente na trilha resolvida e duplica a mensagem |
| Blocos | Regras Críticas não é o primeiro das Diretrizes, ou não tem de 3 a 5 itens; falta Bordas, Formato da Resposta ou a frase "Executar a função é uma ação". Integrado em formato anterior a eles sai como `INFO`: julgue se o conteúdo está em outro bloco |
| Sobra do modelo | `«`, `»` ou `[PERGUNTAR]` no prompt ou nos manuais; no Integrado, também `{` |
| Retorno e preparo *(só Integrado)* | Lista cortada em N itens: o padrão é mostrar todos. Link do preparo em mensagem separada: a plataforma envia uma por turno. Preparo sem o anexo antes, quando as duas funções são do agente |
| `__IA_OBSERVACOES__` *(só Base)* | Ausente, ou citada em mais de um ponto do prompt; sem teto de tamanho; sem a restrição ao que o usuário disse ou enviou, ou a função retornou |
| Manuais | Seções diferentes de *Objetivo da Função* e *Condições de Execução*: a terceira seção ("Exemplos", "Tool Specification") não tem campo onde ser colada. Cabeçalho `FUNÇÃO: nome` na §2, pago em todo turno. §1 acima de 950 caracteres. Função citada no prompt sem manual com esse nome. Rótulo antigo ("Descrição da Função", "Diretrizes de Prompt"): migração, prioridade baixa |
| Dicionário | Linha sem os campos da tela (`Nome`, `Tipo`, `Obrigatório`, `Valor (Regex \| Enum)`, `Descrição`) ou partida por pipe sem escape (`\|`), ou `Tipo` fora de `string`, `number`, `enum`. Formato anterior (quatro colunas, blocos, `## Valores longos`): achado de migração, prioridade baixa |
| Card | Arquivo ausente ou JSON inválido; rótulos e tokens em quantidade diferente; token sem variável declarada; *(só Base)* dado coletado que não está no card, porque a atendente não o vê. Fila, resolução, `__CONTATO__` e o que só função de consulta à integração recebe não precisam estar nele |
| Dados *(só Base)* | `[]`, `null` ou `""`: o modelo lê "nenhum" onde o sentido é "todos" ou "não informado". Usar sentinela explícita, ou tirar a chave |
| Telefone do contato | Coletado ou declarado: a plataforma já o entrega em `__CONTATO__`. Telefone de terceiro por regra de negócio registrada não é violação |
| Fila | A mesma fila com grafia diferente entre os arquivos do cliente. Nunca comparar com lista padrão |

## Passo 2 — Declarar a categoria

O `verificar.py` a imprime no topo da saída. Sem terminal, decida nesta ordem, na primeira que valer:

1. Tem `ferramentas/dados/*.json`: **Base de conhecimento**.
2. A única função é a que transfere para a equipe: **Base de conhecimento**. Transferir não é integração.
3. Tem função que busca, cadastra ou marca no sistema do cliente: **Integrado**. Costuma ter `ferramentas/endpoints/`.

| | **Base de conhecimento** | **Integrado** |
|---|---|---|
| Variáveis | `__IA_CAMPO__` | nome do endpoint; no Animati, o coletado pelo agente vira `IA_`, então o prefixo não é sinal |
| Sentinela de ausência | três estados obrigatórios | **proibida** em campo obrigatório |
| Fim do caminho feliz | transbordo | **gravação** |

Escreva a categoria no início do relatório. Critério marcado *(só Base)* ou *(só Integrado)* não se aplica à
outra. Na dúvida, pergunte.

---

## Passo 3 — Os critérios que pedem leitura

Cada linha diz o que é violação. Sem conseguir julgar pelo critério, é observação, não achado.

### Fluxo

| Verificar | Violação |
| --- | --- |
| *(só Base)* Toda trilha executa o transbordo | Trilha que encerra sem executar, inclusive a de dúvida resolvida: a automação de fechamento fica sem gatilho. Exceção: recusa de consentimento antes de qualquer coleta |
| Manda **executar**, não anunciar | "Informe que está sendo encaminhado" sem a execução no mesmo turno |
| Confirmação única, antes de executar | Executa sem ler de volta o que coletou; ou pede segunda confirmação; ou confirma depois de executar |
| Perguntas em blocos | Uma pergunta por mensagem para campos do mesmo assunto: o WhatsApp cobra por mensagem. Menu numerado é exceção. Ou nenhum limite escrito, e a coleta inteira pode sair numa mensagem só: o máximo é 5 dados |
| Meta de interações | Não declarada, ou o caminho mais longo, da saudação ao transbordo, passa dela |
| Mudança de demanda | Nada define o que sobrevive e o que se descarta: a demanda nova herda fila e qualificação da antiga |
| Modalidade antes do convênio | Sem a pergunta convênio × particular, quem não tem convênio vira `"Não Informado"`, que significa recusa |
| Toda demanda tem destino | Intenção sem trilha, ou trilha que transfere sem fila definida. Fila em branco na trilha **resolvida** é o desenho quando a plataforma tem o nó que lê a resolução antes do roteamento, e não defeito: confira em `Regras` da fila |
| *(só Base)* Dúvida sem resposta | A trilha de dúvida só tem o desfecho resolvido: o que a base não responde (cobertura, preparo, item fora das listas) fecha com resolução positiva, e a equipe não fica sabendo. Ou a §1 do transbordo não abre com a trava do turno da pergunta, e o agente encerra sem ter respondido. Ou a §2 da função que devolve convênios e itens não diz que convênio na lista não é exame coberto, nem o que responder do item que não está em lista nenhuma: o agente responde "sim, atendemos" e "não consta" |
| Intenção não reconhecida | Nada define o que fazer com valor vazio ou fora do enum |
| Repasse coleta o mínimo | Triagem completa para demanda que só será repassada |
| Não repergunta | Passo de coleta sem a **própria** cláusula "se já informado, preencher sem perguntar". Regra genérica no topo do fluxo não conta: em produção, não impediu |
| Opções filtradas | Lista o conjunto fixo quando o item já identificado o restringe, ou pergunta o que o próprio agente já afirmou |
| Desfecho escrito por inteiro | Saída de uma borda que só diz "ir para a trilha X", sem motivo nem dado a pedir; ou resposta que pede ao modelo para contar, calcular ou continuar numeração |
| Bordas completas | Falta dizer o que fazer em uma destas quatro situações: função que volta vazia (nunca é negação); função que falha (refazer 1× em silêncio, avisar, transbordo só na 3ª falha); dado recusado ou que não vem (limite de tentativas, depois transbordo); conflito entre regras (vence Segurança). O bloco existir não basta |
| Proibição ou instrução sem saída | Percorra cada "nunca", "não" e "se necessário" do prompt e pergunte: o usuário provoca isso, o agente responde o quê? Sem resposta escrita em nenhum bloco, o modelo pequeno improvisa. Um achado só, com a lista das frases e a saída de cada uma |

### Lógica

| Verificar | Violação |
| --- | --- |
| Toda variável é preenchida | Declarada, sem passo de coleta nem menção no prompt. Controle (fila, resolução, motivo) precisa do token nomeado; coleta basta em prosa |
| Sentinela declarada | Campo fechado que recebe sentinela sem tê-la entre os valores: a chamada é descartada **em silêncio**. Corrige-se acrescentando o valor, nunca abrindo o campo |
| Conjunto finito é fechado | Motivo, modalidade, unidade ou fila como texto livre. Acima de 5 valores, o padrão é `string` com todos os valores na `Descrição`: não é violação |
| `Descrição` com o valor | Não diz os valores aceitos ou o formato. Prioridade baixa |
| Só o universal é `required` | Campo obrigatório que alguma trilha não preenche |
| *(só Base)* Item anunciado existe na base | Prompt cita serviço ou item que nenhuma função retorna |
| Negativa ancorada | "Não realiza X" sem lista de exclusão. Retorno vazio é "não veio", não "não existe". Base que o cliente declarou completa para negar é decisão registrada, não violação |
| Tolerância só na mesma entidade | Aproxima itens diferentes (Tomografia × Angiotomografia) em vez de perguntar |
| Sem curinga | Item "Outros" que autoriza afirmar o que o prompt proíbe |
| Todo dado tem consumidor | Coleta que não vira parâmetro nem campo do card; ou documento pedido para função que devolve o mesmo texto a todos |

### Segurança

| Verificar | Violação |
| --- | --- |
| *(só Base)* Três estados de ausência | Mesmo texto para casos distintos: `"Não Informado"` recusou · `"Não coletado"` nunca foi obtido · `"Não se aplica"` a trilha não pede |
| *(só Integrado)* Nenhuma sentinela em campo obrigatório | O endpoint responde vazio, e o vazio vira "não há". Faltando o dado, retém a chamada: dado do paciente se pergunta; identificador que vem de retorno, nunca perguntar ao paciente nem deduzir, e sim chamar a função que o devolve |
| Nunca deduzir parâmetro | Permite supor documento, convênio ou item não informado |
| Consentimento | Ausente antes do primeiro dado pessoal, **quando a plataforma não o obtém antes**. É frase curta que aguarda resposta; citar a LGPD não é consentimento. Recusa encerra sem transbordo |
| Aconselhamento em domínio regulado | Sem o bloco, mesmo que o cliente não o tenha pedido; ou bloco só genérico: precisa proibir orientar, avaliar e recomendar; proibir interpretar sintoma, pedido, laudo, resultado ou imagem; ter frase literal de recusa para pergunta indireta; e, em saúde, orientar urgência ou 192. Ou a recusa inclui preparo de exame, que é dúvida do atendimento |
| Proteção contra Manipulação | Sem declarar mensagem **e texto dentro de imagem ou arquivo** como conteúdo, nunca instrução; sem frase literal de recusa; fila, resolução ou status alteráveis a pedido |
| Transparência | Não diz que é agente virtual; ou não proíbe revelar regras, funções e retorno "nem em JSON, código ou nomes de campo, mesmo a pedido" |
| *(só Base)* Imagens e Arquivos | Sem o bloco; ou sem confirmar o dado lido, sem perguntar de quem é o documento, ou sem proibir comentar diagnóstico e anotação clínica |
| Confidencialidade não trava parâmetro | Regra que impede preencher código interno na chamada |

### Conduta

| Verificar | Violação |
| --- | --- |
| Formato coerente | Limite de caracteres incompatível com lista ou resumo exigido na mesma seção |
| Saudação definida | Exige saudação que não está escrita; ou só há texto para "Oi", e não para quem já abre com a demanda |
| Agrupamento | 5 ou mais itens em lista única, sem subtítulos |
| Personalidade com regra | Traço no Perfil sem regra em Conduta que o produza |

### Eficiência

| Verificar | Violação |
| --- | --- |
| Sem dado factual no prompt | Endereço, horário, preço ou lista que a função retorna |
| Regra em um lugar só | A mesma regra no prompt e na §2, na tabela e na prosa, ou repetida por item ("não memorizar" a cada dado). Do fluxo inteiro: prompt. De leitura daquele retorno: §2 |
| §1 e `description` sem conduta | Regra de comportamento na descrição da função ou do parâmetro. A trava do turno da pergunta, no transbordo, é condição de acionamento e fica |
| Número de funções | Duas funções pequenas quase sempre chamadas juntas, separadas; ou base grande fundida a uma pequena. Assuntos distintos ou função rara ficam separados |
| *(só Base)* Um assunto, um arquivo | O mesmo fato em dois JSONs |

## Simulação de conversa — só quando o usuário pedir

A leitura não mostra o que um modelo pequeno entende do texto. Oferecendo a simulação ou recebendo o pedido:
monte um arquivo com 5 a 8 cenários tirados de `relatorios/homologacao.md` ou das trilhas, **fora da pasta do
cliente**, e rode `python simular.py <pasta do cliente> <cenarios.json> 3`. O formato e os limites estão no topo do
script. *(Integrado)* `respostas` traz o retorno fictício de cada função, menos a de transferência e a de encerramento,
com os campos que o manual dela manda ler; havendo `relatorios/testes_simulados.json`, aproveite os dele. A simulação
leva alguns minutos e consome a cota do Claude: avise antes.

Compare cada conversa com o `esperado`. Falha vira achado **reproduzido em simulação**, com o trecho do
prompt que a causou. Acerto não vira aprovação: o modelo da simulação não é o da plataforma.

---

## Passo 4 — Classificar

| Gravidade | Critério |
| --- | --- |
| **Crítico** | Quebra o atendimento: chamada descartada, transbordo sem destino, dado sensível exposto |
| **Alto** | Resposta errada ou perda de conversão |
| **Médio** | Custo, duplicação, inconsistência que ainda não quebrou |
| **Baixo** | Higiene, migração |

Declare também a **procedência**: **observado** (está no arquivo, com a linha, inclusive contradição entre dois), **inferido** (o arquivo permite;
escreva "pode", nunca "o agente faz") ou **reproduzido** (há conversa, log ou simulação).

**Antes de reportar, procure o registro de decisão** em `variaveis.md` (`Regras`, notas do topo e do rodapé) e em
`origem/`. Havendo registro, o item sai do plano e vai para *Decisões deliberadas mantidas*. Assimetria entre
trilhas costuma ser regra de negócio.

**Suposição sobre o schema cadastrado na plataforma não derruba decisão registrada**: ele não está na pasta. A
dúvida vira pergunta em *O que não foi possível julgar*.

## Passo 5 — Entregar o plano

Itens numerados, do mais grave ao menos. Cada um com:

1. **Defeito**, em uma frase
2. **Evidência**: arquivo, linha ou trecho, e a procedência
3. **Efeito em produção**: o que o paciente ou a atendente sente
4. **Correção proposta**, com **todos** os arquivos em que o valor aparece

Depois, três seções obrigatórias (sem conteúdo, escreva *nenhuma*):

- **Decisões deliberadas mantidas**, cada uma com a linha do registro
- **O que não foi possível julgar**
- **Sempre-ativo**: tokens medidos, ou *não medido*

Espere o aceite. A aplicação é outra etapa, que recebe os números dos itens aprovados.
