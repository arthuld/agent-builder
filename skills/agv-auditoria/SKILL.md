---
name: agv-auditoria
description: Use somente quando o usuário pedir explicitamente a auditoria ou revisão de um agente virtual já criado, nomeando o cliente. Propõe um plano de correção e não aplica alterações. Não usar para criar agente novo.
argument-hint: "[cliente]"
arguments: [cliente]
disable-model-invocation: true
allowed-tools: Read, Grep, Glob, Bash
metadata:
  version: "3.10.0"
---

# Auditar Agente Virtual

Audita a configuração de um agente virtual em cinco dimensões — **Fluxo · Lógica · Segurança · Conduta ·
Eficiência** — e entrega um plano de correção aprovável.

**Diagnóstico e proposta. Não aplica.** A separação entre auditar e escrever é o que impede uma auditoria de
"consertar" um config correto para satisfazer um falso positivo.

## Esta skill é autocontida

Todos os critérios estão aqui. **Não** consulte convenções externas nem a configuração de outro cliente. Se
houver convenções externas e elas **contradisserem** este arquivo, pare e diga qual é a divergência.

## Cada regra tem critério de violação — julgue, não apenas observe

Uma medição real mostrou o defeito que esta versão corrige: sem o critério, o auditor sabe *que* algo deve
existir mas não *como* deve ser, então reporta como observação em vez de achado. Ele escreveu:

> *"Sei que exige mascaramento de CPF, não sei o formato. Verifiquei só presença/ausência."*

A regra de mascaramento não existe mais, mas o modo de falha é o mesmo em qualquer critério: sem o limiar
escrito junto, a verificação degrada para presença/ausência sem ninguém perceber.

Por isso cada linha das tabelas abaixo traz **o que verificar** e **o que conta como violação**. Sem os dois,
o achado não é acionável e vira discussão.

## O modelo alvo

Os agentes auditados aqui rodam em **`gpt-5.4-nano`**. A plataforma não expõe `reasoning_effort`: vale o
default do modelo, que no nano é `none`. É a mesma premissa sob a qual as skills de criação escrevem, e ela
muda o que conta como defeito:

- **Borda não escrita é comportamento inventado.** Modelo pequeno não infere o passo que falta — improvisa.
  Uma borda implícita num agente frontier é folga; aqui é bug.
- **Saída fechada é controle.** Enum, template literal e tabela de decisão são as únicas restrições
  estruturais disponíveis — a plataforma não expõe `allowed_tools`, `reasoning_effort` nem modo strict.
  Afrouxar um enum para acomodar um valor é remover o último controle que não depende de o modelo obedecer.
- **Prompt mais explícito não é prompt inchado.** Não reporte como excesso a redundância que existe para
  fechar uma borda.

**Se o modelo mudar, revise esta seção antes de aplicar critério nenhum.**

**Prazo:** o `gpt-5.4-nano` sai da API em 01/04/2027, e o substituto indicado é o `gpt-6-luna`, cujo
default de `reasoning_effort` é `medium`. A premissa de `none` não se transfere sozinha: confirme-a no
modelo novo antes de reaproveitar estas escolhas.

## O contrato do runtime — o que chega ao modelo

Sem esta tabela não há como separar defeito de runtime de defeito apenas documental, e a auditoria reporta
os dois com a mesma gravidade:

| Artefato | Campo da plataforma | Chega ao modelo |
| --- | --- | --- |
| As 4 seções de `config/agente.md` | Perfil · Diretrizes · Conduta · Segurança | **sempre-ativo** |
| §1 do manual | **Objetivo da Função** | **sempre-ativo** |
| §2 do manual | **Condições de Execução** | **sempre-ativo** |
| Schema da função — nome, parâmetros, `description` de cada um | cadastro da função | **sempre-ativo** |
| JSON de `ferramentas/dados/` | retorno da função | só no turno da chamada |
| `config/clienteinfo.json` | outro módulo | **nunca** — é a tela da atendente humana |
| `origem/`, `relatorios/` | — | **nunca** |

Sempre-ativo é pago em **todos** os turnos, inclusive naqueles em que nenhuma função é chamada. **As duas
seções do manual são sempre-ativas**, e regra duplicada entre o prompt e a §2 custa token de verdade, não só
deriva. Uma medição feita sob a premissa antiga — a de que a §2 era documentação — subestima o custo do
agente por uma §2 inteira vezes o número de funções.

## Localizar o cliente

**Não há caminho fixo.** Descubra a pasta do cliente procurando aquela que contém `config/agente.md`:

```bash
find . -type d -name "$ARGUMENTS" | while read -r d; do [ -f "$d/config/agente.md" ] && echo "$d"; done
```

Mais de um resultado: confirme qual antes de seguir. Nenhum: diga isso e pare.

---

## Passo 0 — Determinar a categoria. **Antes** de aplicar critério nenhum.

Há dois tipos de agente neste workspace, e **metade dos critérios abaixo só vale para um deles**. Aplicar os
critérios errados produz ruído de alta gravidade num relatório que se vende por acionabilidade.

```bash
cd "<pasta do cliente>"   # todos os comandos desta skill rodam a partir dela

# Categoria: a presença da base estática é o sinal primário
ls ferramentas/dados/*.json 2>/dev/null | wc -l     # 0 => Integrado, >0 => Base de conhecimento

# confirmação: só o Integrado tem a relação de endpoints versionada. Não use o prefixo IA_ como sinal:
# o Animati também nomeia com IA_ o que o agente coleta.
ls -d ferramentas/endpoints 2>/dev/null   # existe => Integrado
```

**Contar seções do manual não distingue mais as categorias** — as duas têm 2 seções, `Objetivo da Função` e
`Condições de Execução`, que são os nomes dos campos da plataforma. Manual com 3 seções, ou com os rótulos
antigos (`Descrição da Função`, `Diretrizes de Prompt`, `Exemplos Práticos de Diálogos`), é agente escrito
sob a convenção anterior: reportar como achado de migração, não como sinal de categoria.

| Sinal | **Base de conhecimento** | **Integrado** |
|---|---|---|
| `ferramentas/dados/*.json` | existe | **não existe** |
| Nome de variável | `__IA_CAMPO__` | **nome do retorno do endpoint** (`EMPRESA_ID`, `PACIENTE_ID`); o coletado pelo agente segue a relação na Clinux (`CPF_DIGITADO`) e vira `IA_` no Animati |
| `ferramentas/endpoints/` | não existe | **existe** |
| Sentinelas de ausência | três estados obrigatórios | **proibidas** em campo obrigatório — retém a chamada e pergunta |
| Fim do caminho feliz | transbordo | **gravação no sistema** |
| Retorno vazio | **não** autoriza negar, salvo base que o cliente declarou autoritativa | **nunca** indica ausência — só a lista de exclusão autoriza negar |

**Declare a categoria detectada no início do relatório.** Onde um critério estiver marcado *(só Base de
conhecimento)* abaixo, **não o aplique** a um agente Integrado — e vice-versa. Na dúvida sobre a categoria,
pergunte; não escolha em silêncio.

---

## Passo 1 — Ler tudo antes de julgar qualquer coisa

`config/agente.md` · `config/variaveis.md` · `config/clienteinfo.json` · todos os
`ferramentas/manuais/*.md` · todos os `ferramentas/dados/*.json` **quando existirem**.

**Auditoria parcial produz achado falso.** Metade dos defeitos deste tipo de agente é contradição *entre*
arquivos — o prompt diz uma coisa e o manual diz outra. Só se enxerga lendo os dois.

---

## Passo 2 — As cinco dimensões, com critério

### Fluxo

| Verificar | Violação |
| --- | --- |
| *(só Base de conhecimento)* Toda trilha termina executando a função de transbordo | Trilha que encerra sem executar. **Única exceção:** recusa de consentimento antes de qualquer coleta. Num agente **Integrado** o caminho feliz termina em **gravação**, não em transbordo — não reportar como violação |
| *(só Base de conhecimento)* A trilha de informação resolvida **também** executa | "Dúvida sanada → encerrar sem acionar" — deixa a automação de fechamento sem gatilho |
| Instrução manda **executar**, não anunciar | "Informe que está sendo encaminhado" sem a execução na mesma resposta |
| Resumo confirmado **uma vez**, antes de executar | O agente confirma os dados coletados e executa no turno em que a confirmação chega. **Violação:** transbordar sem confirmar nada; ou pedir uma segunda confirmação, ou confirmar **depois** de a função já ter rodado — aí ele para num estado que nenhum passo resolve |
| Nenhuma despedida ou aviso de transferência no prompt | "Vou transferir você para a nossa equipe agora" escrito no conteúdo de prompt. Quem envia a mensagem de encerramento ou transferência é a **plataforma**, depois da chamada, derivando-a das variáveis. Prompt que a escreve produz três defeitos: promete atendente na trilha resolvida, duplica a mensagem da plataforma, e diverge de si mesmo quando o texto aparece em mais de um lugar |
| Perguntas agrupadas em blocos relacionados | Uma pergunta por mensagem onde os campos pertencem ao mesmo bloco. A cobrança do WhatsApp é por mensagem: cada pergunta isolada é custo de canal sem ganho de precisão. **Exceção:** menu numerado, onde a escolha é uma por vez |
| Fluxo cabe na meta de interações | Caminho mais longo acima da meta declarada, ou meta não declarada. Contar as mensagens do agente da saudação até o transbordo |
| Mudança de demanda reclassifica | Nada define o que acontece quando o usuário troca de assunto no meio. A nova demanda herda fila, qualificação ou item de interesse da anterior, e o atendente recebe um caso coerente com a conversa errada |
| Modalidade de pagamento antes do convênio | Domínio com convênio ou plano sem bifurcação convênio × particular. Quem não tem convênio esgota as tentativas e é gravado como `"Não Informado"` — que significa **recusou informar**, não "não tem" |
| Toda demanda tem destino | Valor de intenção sem trilha, ou trilha **que transfere para atendente** sem fila definida antes de executar. **Não é violação:** a trilha de informação resolvida com a fila em branco, quando a plataforma tem nó de decisão que lê a resolução antes do roteamento — ali a fila vazia é o desenho, e preenchê-la mandaria uma dúvida já resolvida para a fila de um atendente. Confirme na linha `Regras` da fila em `variaveis.md` (no formato antigo, a coluna de validação) |
| Fallback de intenção não reconhecida existe | Borda implícita: nada define o que fazer com valor vazio ou fora do ENUM |
| Trilha de repasse coleta o mínimo | Triagem cadastral completa para demanda que só será repassada |
| Passo não repergunta dado já dado | Passo de coleta sem cláusula própria de "se já informado, preencher sem perguntar". **Regra genérica no cabeçalho do fluxo não conta** — medida em produção: existia, e o agente ainda assim reperguntou se era agendamento ou dúvida depois de o usuário abrir com "quero agendar uma acupuntura" |
| Lista de opções filtrada pelo que se aplica | Instrução manda listar o conjunto fixo (as N unidades, todos os turnos) quando o item já identificado restringe o conjunto — ou o agente reabre como pergunta um fato que ele mesmo afirmou turnos antes. Oferece escolha que será negada depois, e o usuário percebe |

### Lógica

| Verificar | Violação |
| --- | --- |
| Toda variável declarada tem algo que a preencha | Variável em `variaveis.md` sem passo de coleta nem menção no prompt. **Controle** (fila, resolução, trilha) precisa do token nomeado; **coleta** basta em prosa |
| Variável e card batem | Token em `variaveis.md` ausente do `clienteinfo.json`, ou o inverso — chega vazia ao atendente |
| Dicionário com os campos da tela | Dicionário fora do formato atual — tabela com uma linha por variável e as colunas `Nome`, `Tipo`, `Obrigatório`, `Valor (Regex \| Enum)`, `Descrição` —, ou linha sem alguma dessas colunas, ou `Tipo` fora de `string`, `number`, `enum`. `Descrição` sem o valor que o campo recebe (valores do `enum`, formato do regex) é achado de prioridade baixa. Os formatos anteriores — tabela de quatro colunas (até 27/11/2026), um bloco por variável (27/11 a 08/12/2026) e a seção `## Valores longos` (08 a 16/12/2026, hoje os valores vão na `Descrição`) — são achado de **migração**, de prioridade baixa: a conversão é reestruturação e exige round-trip |
| Arrays do card pareados | Rótulos e tokens com tamanhos diferentes no mesmo bloco — desalinha em silêncio |
| Grafia de fila consistente | Mesma fila escrita diferente entre `agente.md`, `variaveis.md` e o manual de transbordo. **Comparar entre os arquivos do cliente**, nunca contra uma lista padrão — o cliente pode ter filas próprias |
| Sentinela declarada no `enum` | Campo com `enum`/`pattern`/`format` recebendo uma das três sentinelas sem tê-la na lista — a chamada é descartada **em silêncio**. A correção é acrescentar a sentinela ao `enum`, **não** trocar o campo por string livre: num agente que roda em modelo pequeno, o enum é a única restrição estrutural disponível. Schema afrouxado para acomodar sentinela é defeito |
| Conjunto finito declarado como `enum` | Campo de valores finitos — motivo, modalidade, unidade, fila — com `Tipo: string` em vez de `enum` (no formato antigo, descrito em prosa na Regra de Validação). O formulário de função da plataforma aceita `enum`; campo fechado deixado como texto livre devolve ao modelo a decisão que o schema podia tomar |
| Só o universal é `required` | Campo que trilhas sem coleta não preenchem marcado como obrigatório |
| *(só Base de conhecimento)* Função anunciada existe na base | Prompt cita serviço, exame ou item que o `get_*` não retorna |
| Toda negativa está ancorada | "Não realiza X" sem lista de exclusão explícita. Retorno vazio **não** autoriza negar: significa "não veio", não "não existe". Vale nas duas categorias. **Não é violação** em Base de conhecimento quando houver registro de que o cliente declarou a base como lista autoritativa para negar — é decisão deliberada (Passo 4) |
| Tolerância fuzzy limitada à mesma entidade | Aproximação entre entidades diferentes (Tomografia/Angiotomografia). Em dúvida, falhar fechado |
| *(só Base de conhecimento)* Sem valor ambíguo nos dados | `[]` onde o sentido é "todos" — é lido como "nenhum". Sentinela explícita (`["Todos"]`) |
| Sem curinga que anula proibição | Item tipo `"Outros"` que autoriza afirmar disponibilidade do que o prompt proíbe |
| Todo dado coletado tem consumidor | Passo de coleta cujo dado não vira parâmetro de função nem campo do card. Separar **orientação geral** ("quais são os canais") de **consulta individual** ("qual é o meu resultado"): a primeira não precisa de identificador. Pedir documento para uma função que devolve o mesmo texto para todo mundo faz a função parecer uma consulta autenticada que ela não é |
| Telefone do contato não é coletado | Passo de coleta ou variável para o telefone de quem está na conversa. A plataforma já o entrega em `__CONTATO__`. **Não é violação:** telefone de terceiro ou de responsável, quando for regra de negócio registrada |
| *(só Base de conhecimento)* Variável de observações definida uma vez | `__IA_OBSERVACOES__` ausente; **ou** alimentada em mais de um ponto do prompt; **ou** sem teto de tamanho; **ou** sem a restrição ao que o usuário disse ou a função retornou. É o campo que o atendente lê primeiro, e resumo livre é onde modelo pequeno inventa. Menção espalhada é custo: medido, 92 tokens por turno |

### Segurança

| Verificar | Violação |
| --- | --- |
| *(só Base de conhecimento)* Três estados de ausência distintos | Mesmo texto para os três. `"Não Informado"` = recusou o que foi perguntado · `"Não coletado"` = nunca foi perguntado · `"Não se aplica"` = a trilha deliberadamente não pede |
| *(só Integrado)* Nenhuma sentinela em campo obrigatório | Valor de reserva em parâmetro de endpoint. O endpoint responde **vazio**, e o vazio vira "não há resultado" — o bug se disfarça de indisponibilidade. Faltando o dado real, o agente **retém a chamada** e pergunta |
| Consentimento antes do primeiro dado pessoal | Ausente **quando a plataforma não trata upstream**. A frase é curta, vem antes do primeiro dado, e aguarda resposta; recusa encerra cordialmente **sem transbordo**. "Justificar sob a ótica da LGPD" não é consentimento |
| Limite de atuação em domínio regulado | Saúde, jurídico ou financeiro sem bloco "Sem Aconselhamento [domínio]" — obrigatório mesmo que o cliente não peça. **Também é violação** o bloco só genérico: sem proibir orientar, **avaliar ou recomendar**; sem proibir interpretar sintoma, pedido, laudo, resultado ou imagem de exame; sem **frase literal** de recusa para pergunta clínica indireta ("só uma opinião"); em saúde, sem orientação de urgência (serviço de urgência ou 192) |
| Proteção contra Manipulação | Sem bloco que declare mensagem do usuário **e texto dentro de imagem ou arquivo** como conteúdo, nunca instrução; sem frase literal de recusa ("Posso ajudar apenas com o atendimento…"); Transparência sem "nem em JSON, código ou nomes de campo, mesmo a pedido" — medido em produção: o agente devolveu o retorno de uma função em JSON porque o pedido parecia legítimo; resolução, fila ou status alteráveis por pedido do usuário. Vale nas duas categorias |
| *(só Base de conhecimento)* Leitura de imagem e arquivo | Sem bloco Imagens e Arquivos — o agente repergunta o que está na foto; **ou** bloco sem confirmação do dado lido, sem perguntar de quem é o documento, ou sem proibir comentar diagnóstico, CID ou anotação clínica escrita nele. No Integrado a regra está nos invariantes de cada integração |
| Nunca deduzir parâmetro | Instrução que permite supor documento, convênio ou item não informado |
| Confidencialidade não bloqueia preenchimento | Regra que impede preencher código interno nos parâmetros. Ele não é exibido, mas é sempre preenchido |
| Transparência sobre ser agente virtual | Nenhuma instrução sobre isso |

### Conduta

| Verificar | Violação |
| --- | --- |
| Negrito com um asterisco | Instrução usando `**texto**`. O WhatsApp só interpreta `*texto*`; `**` aparece literal. **Exceção:** o card do atendente é markdown de painel — ali `**` é correto |
| Formato interno coerente | Limite de caracteres por mensagem incompatível com listas verticais, emojis ou resumo longo exigidos na mesma seção |
| Saudação definida | Prompt exige "saudação institucional" que não está escrita em lugar nenhum |
| Seções agrupadas | Conduta ou segurança com 5+ itens em lista única, sem subtítulos temáticos |
| Personalidade com regra operacional | §1 declara um traço ("empática", "acolhedora") sem nenhuma regra em Conduta que o produza |

### Eficiência

| Verificar | Violação |
| --- | --- |
| Nenhum dado factual chumbado no prompt | Endereço, horário, preço ou lista que a função retorna, repetidos no sempre-ativo |
| Número de funções justificado pela conta dos dois lados | **Fundir economiza** uma §1 + §2 + schema por turno, em todos os turnos. **Fundir custa** carregar o JSON da outra em toda chamada isolada — a plataforma devolve o arquivo cheio, sem filtro por parâmetro. **Violação:** duas funções quase sempre acionadas juntas e ambas com base pequena, mantidas separadas; **ou** uma base grande fundida a uma pequena, fazendo toda consulta à pequena pagar as duas. Não reportar fusão de assunto genuinamente distinto: função raramente acionada é carga preguiçosa, e separá-la é o desenho certo |
| Descrição de função e de parâmetro sem conduta | Regra de comportamento na §1 ou na `description` de um parâmetro — sempre-ativo duplicando o prompt |
| Regra geral de dados declarada uma vez | Repetição de "não memorizar" a cada item, ou duas declarações do mesmo princípio |
| Sem duplicação entre prompt e manual | Tabela ou regra verbatim nos dois. Custa **token** — a §2 é sempre-ativa — e custa **deriva**: a próxima correção vai num lado só. Regra que vale para o fluxo inteiro fica no prompt; regra de leitura do retorno daquela função fica na §2 |
| *(só Base de conhecimento)* Um assunto, um arquivo dono | Mesmo fato em dois JSONs de dados |
| Descrição de função ≤ 950 caracteres | §1 acima do teto — é pago em 100% dos turnos. A §2 **não** tem teto duro, mas entra na medição do sempre-ativo |
| Manual com exatamente 2 seções, nomeadas pelos campos | `## 1. Objetivo da Função` · `## 2. Condições de Execução`, nas duas categorias. Seção a mais — tipicamente "Exemplos Práticos de Diálogos" ou "Tool Specification"/JSON Schema — não tem campo onde ser colada. Rótulo antigo é achado de migração |
| Sem cabeçalho `FUNÇÃO: nome` na §2 | Linha `FUNÇÃO: nome_da_funcao`, com ou sem moldura de `====`, no topo das Condições de Execução. A plataforma já sabe de qual função o campo é, e o cabeçalho é pago em todo turno, uma vez por função — medido, de 25 a 154 tokens por turno por agente |
| Prompt com exatamente 4 seções `##` | Quinta seção — a tela da plataforma tem quatro campos, e a quinta não tem onde ser colada |
| Sem caminho de arquivo no prompt | `config/agente.md`, `§2` ou nome de pasta citados no conteúdo que vira prompt |
| Markdown estrutura o prompt, nunca XML | Tags XML (`<perfil>`, `<etapa>`, `<regras>`, `<item>`) estruturando `config/agente.md` ou o bloco de diretrizes de um manual. Medido nos agentes existentes: trocar os headers markdown por tags custa **+217 tokens por turno por agente** (+5% do campo), sem ganho documentado — e o que o XML delimitaria, a plataforma já delimita, porque os 4 campos são entradas separadas. A documentação do modelo não prescreve formato; os blocos XML dos exemplos dela são orquestração multi-etapa de modelo frontier, não este caso |

---

## Passo 3 — Verificações mecânicas

Rode, não estime. Cada uma já pegou defeito real.

**Atalho:** `python verificar.py <pasta do cliente>` roda de uma vez as checagens mecânicas que um
script consegue fazer e mede o sempre-ativo. O arquivo `verificar.py` fica na mesma pasta deste
`SKILL.md`. Cada `FALHA` que ele imprime é correção pendente; `INFO` é ponto para conferir à mão. Sem
terminal, ou sem `tiktoken` instalado, faça as checagens à mão e escreva *não medido* no relatório —
nunca uma estimativa. O script não substitui os itens que pedem leitura: fluxo, fila de cada demanda,
consumidor de cada dado.

Os comandos abaixo são o mesmo conjunto, um a um, para quem não tem Python:

```bash
# seções do prompt (esperado 4) — as duas categorias
grep -c '^## ' config/agente.md

# manuais fora do padrão — esperado 2 nas duas categorias
for f in ferramentas/manuais/*.md; do echo "$(grep -c '^## ' "$f") $f"; done

# rótulo antigo de seção — achado de migração, não de categoria
grep -rln 'Descrição da Função\|Diretrizes de Prompt\|Exemplos Práticos' ferramentas/manuais/

# cabeçalho FUNÇÃO: no topo da §2 — as duas categorias (qualquer acerto é violação)
grep -n 'FUNÇÃO:' ferramentas/manuais/*.md

# seção de schema que não deveria existir — as duas categorias
grep -rl 'Tool Specification' ferramentas/manuais/

# despedida ou aviso de transferência escrito no prompt — quem envia é a plataforma
grep -niE 'vou (te )?transferir|estou (te )?encaminhando|vou encerrar|ate logo|até logo' config/agente.md

# variável declarada e ausente do card — as duas categorias
# o regex NÃO pode ancorar em `IA_`: num agente Integrado as variáveis são
# nomes de parâmetro de endpoint, e ancorar em IA_ faz os dois lados voltarem
# vazios — a checagem passa sem ter verificado nada (falso negativo silencioso).
# lê os três formatos do dicionário: tabela com `| `NOME` |` (atual, e a de quatro colunas até 27/11/2026) e blocos `### NOME` (27/11 a 08/12/2026)
comm -23 <(grep -oE '^(\| `_{0,2}[A-Z][A-Z0-9_]+_{0,2}`|### `?[A-Z][A-Z0-9_]+)' config/variaveis.md | grep -oE '[A-Z][A-Z0-9_]+' | sed 's/_*$//' | sort -u) \
         <(grep -oE '[A-Z][A-Z0-9_]{2,}' config/clienteinfo.json | sed 's/_*$//' | sort -u)

# negrito duplo no que vira prompt — as duas categorias
grep -c '\*\*' config/agente.md

# caminho de arquivo citado no prompt — as duas categorias
grep -nE 'config/|ferramentas/|§[0-9]' config/agente.md

# formato do prompt: markdown, nunca XML — as duas categorias
# qualquer acerto aqui é violação: o conteúdo que vira prompt se estrutura
# com headers markdown, não com tags. Cobre o prompt e os manuais.
grep -nE '</?[a-zA-Z_][a-zA-Z0-9_-]*>' config/agente.md ferramentas/manuais/*.md

# valor ambíguo nos dados — SÓ Base de conhecimento
[ -d ferramentas/dados ] && grep -n '\[\]\|null' ferramentas/dados/*.json

# variável de observações definida em um único ponto — SÓ Base de conhecimento (esperado: 1)
grep -c 'IA_OBSERVACOES' config/agente.md

# coleta do telefone do contato — as duas categorias (a plataforma já o entrega em __CONTATO__)
grep -niE 'telefone|celular' config/agente.md config/variaveis.md

# card é JSON válido — as duas categorias
python -c "import json;json.load(open('config/clienteinfo.json',encoding='utf-8'))"

# toda negativa do prompt está ancorada — as duas categorias
# ("não realiza" só pode vir de lista de exclusão explícita, ou de base que o cliente declarou autoritativa)
grep -nE 'não realiza|não atende|não oferece' config/agente.md
```

---

## Passo 4 — Classificar, e separar achado de observação

**Gravidade:**

| | Critério |
| --- | --- |
| **Crítico** | Quebra o atendimento em produção: chamada descartada, transbordo sem destino, dado sensível exposto |
| **Alto** | Produz resposta errada ou perde conversão: nega o que a clínica faz, afirma o que não pode |
| **Médio** | Custo, duplicação, inconsistência que ainda não quebrou |
| **Baixo** | Higiene |

**Procedência**, declarada ao lado da gravidade. São três, e elas não se misturam:

| | O que é | Como escrever |
| --- | --- | --- |
| **Observado** | Está no arquivo, e você cita a linha. Contradição entre dois arquivos entra aqui | "`agente.md:33` obriga X; `variaveis.md:18` exige Y" |
| **Inferido** | O arquivo permite o defeito, mas você não viu acontecer | "pode produzir", "fica indeterminado" — nunca "o agente faz" |
| **Reproduzido** | Alguém rodou e viu. Só use quando houver conversa, log ou teste | "medido em produção: o agente reperguntou..." |

*Motivo:* sem isso os três viram "Alto", e o cliente não sabe qual foi visto e qual foi deduzido. Risco
inferido relatado como incidente comprovado queima a credibilidade do relatório inteiro na primeira vez que
alguém confere.

**Achado ≠ observação.** Se você não tem o critério para julgar, é observação — diga isso em vez de reportar
como violação. Auditoria que classifica dúvida como defeito faz o cliente corrigir o que estava certo.

**Decisão deliberada não é defeito — e você confere antes de reportar.** Para cada candidato a achado,
procure registro de intenção em três lugares: a linha **`Regras`** de cada variável em `variaveis.md` (no formato antigo, a coluna Regra de Validação), a nota de
aplicação no rodapé dele, e o material em `origem/`. Havendo registro, o item **não entra no plano**: vai
para a seção *Decisões deliberadas mantidas* do Passo 5, com a linha do registro. Assimetria entre trilhas
costuma ser regra de negócio, não descuido.

**Inferência sobre o schema da plataforma não derruba decisão registrada.** "O campo é ENUM e não aceita
vazio", "o parâmetro deveria ser obrigatório" — o schema não está na pasta do cliente. Se a dúvida existir,
ela vai para *o que não foi possível julgar*, como pergunta ao cliente, nunca como achado.

*Motivo:* medido — com a regra só enunciada, a auditoria classificou como **Crítica** a fila em branco da
trilha resolvida, documentada no `variaveis.md`, a partir de uma inferência sobre um schema que ela não tinha
visto. O cliente corrigiria o que estava certo.

---

## Passo 5 — Entregar o plano

Ordenado do mais grave para o menos. Cada item com:

1. **O defeito**, em uma frase
2. **Arquivo e evidência** — a linha, a contagem, o trecho — com a **procedência**: observado, inferido ou
   reproduzido
3. **O efeito em produção** — o que o usuário ou o atendente sente
4. **A correção proposta**

Depois dos itens, duas seções, **ambas obrigatórias** — sem conteúdo, escreva *nenhuma*:

- **Decisões deliberadas mantidas** — o que parecia defeito e tem registro de intenção, cada uma com a linha
  do registro (Passo 4). É o que impede a próxima auditoria de reportar o mesmo item como novo.
- **O que não foi possível julgar** — por falta de critério ou de informação do cliente, incluindo as dúvidas
  sobre o schema da plataforma.

**Não aplique nenhuma alteração até confirmação explícita.** Depois do aceite, as correções são pedidas em
conversa — esta skill não escreve no cliente.

---

## Common Mistakes

| Erro | Correção |
| --- | --- |
| Auditar só o `agente.md` | Metade dos defeitos é contradição entre prompt e manual |
| Reportar observação como violação | Sem critério, é observação. Dizer isso é informação útil |
| Tratar assimetria como descuido | Costuma ser regra de negócio. Verificar antes |
| Comparar filas com uma lista padrão | Auditar a coerência **entre os arquivos do cliente** |
| Achado sem evidência | Linha, contagem ou trecho — senão vira discussão |
| Risco inferido escrito como incidente | Declarar a procedência. "Pode produzir" e "o agente faz" não são a mesma frase |
| Medir o sempre-ativo sem as §2 | As duas seções do manual são campos da plataforma. Fora da conta, o custo do agente sai subestimado |
| Achado sem efeito em produção | "Viola a convenção" não move ninguém; "o atendente recebe vazio" move |
| Aplicar a correção | Esta skill propõe. A aplicação é pedida depois |
