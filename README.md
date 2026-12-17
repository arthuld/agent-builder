# agent-builder

<p>
  <img alt="plugin" src="https://img.shields.io/badge/plugin-v2.16.0-1f6feb">
  <img alt="skills" src="https://img.shields.io/badge/skills-8%20ativas-2da44e">
  <img alt="custo" src="https://img.shields.io/badge/sempre--ativo-~512%20tok-8250df">
  <img alt="padrão" src="https://img.shields.io/badge/padr%C3%A3o-Agent%20Skills-555555">
  <img alt="validação" src="https://img.shields.io/badge/valida%C3%A7%C3%A3o-RED%20%2F%20GREEN-bf8700">
</p>

Skills para **criar, auditar e documentar agentes virtuais de atendimento por WhatsApp** baseados em
OpenAI Function Calling.

---

## Por que isto existe

Configurar um agente de atendimento é escrever um contrato: o que ele pode afirmar, o que precisa
perguntar antes de agir, e para quem passa a bola quando não sabe. O trabalho não é difícil. É fácil de
fazer *quase* certo, e o quase não aparece em teste.

Os defeitos que chegam em produção se repetem: regra obrigatória num arquivo que o modelo nunca recebe,
convênio deduzido de outro parecido, pergunta repetida depois de já respondida, transbordo apontando para
uma fila fora do enum e descartado em silêncio. Nada disso é erro de digitação. É erro de arquitetura de
prompt, e só aparece comparando arquivos entre si.

Este plugin transforma esse acúmulo em processo. **Cada regra vem com o motivo ao lado**, porque regra sem
motivo é regra que a próxima revisão "simplifica", trazendo de volta o defeito que ela evitava.

▸ **Para quem opera** configuração de agentes de pré-atendimento e precisa que a próxima pessoa consiga
revisar o que foi feito.
▸ **Autocontidas.** Cada skill traz por dentro as regras, os formatos e os critérios de verificação. Não
dependem de documento externo nem de pasta fixa: a pasta do cliente é descoberta pelo conteúdo, e quando
não existe nenhuma a skill pergunta onde criar.

---

## Instalação

As skills seguem o padrão aberto [Agent Skills](https://agentskills.io), então rodam nos três runtimes.
Instaladas, valem em **qualquer projeto**: não é preciso clonar o repositório nem montar pasta.

### Claude Code

```bash
claude plugin marketplace add https://github.com/arthuld/agent-builder
```

```bash
claude plugin install agent-builder@agent-builder
```

### Antigravity CLI (`agy`)

Gerenciador de plugin próprio, no mesmo padrão do Claude Code:

```bash
agy plugin install agent-builder@agent-builder
```

O alvo aceita `plugin@marketplace`; `agy plugin list` mostra o que está importado. Quem vinha do Gemini CLI
tem ainda `agy plugin import gemini`, que traz as extensões já instaladas lá.

### opencode

Não tem comando de instalação: descobre por diretório. Clone e copie as pastas `agv-*` para
`~/.agents/skills/`, caminho interoperável lido tanto pelo opencode quanto pelo Antigravity
(`~/.config/opencode/skills/` também serve, mas só o opencode):

```powershell
git clone https://github.com/arthuld/agent-builder.git; New-Item -ItemType Directory -Force ~/.agents/skills; Copy-Item -Recurse -Force agent-builder/skills/agv-* ~/.agents/skills/
```

Copie **apenas** as pastas `agv-*`: o opencode varre subdiretórios em profundidade, então uma pasta de
skills fora de circulação colocada ali seria carregada como skill ativa. Como é cópia e não instalação,
**precisa ser refeita a cada atualização**, porque não há update automático. Num projeto que já tenha
`.agents/skills/`, o opencode lê dali direto, sem instalação nenhuma.

---

## As oito skills

| Skill | O que você recebe no fim | Alcance |
|---|---|---|
| `/agv-novo-dinamico` | A configuração de um agente de **interação livre**: o usuário escreve o que quer, o agente classifica a demanda e conduz. Pasta completa, pronta para colar nos campos da plataforma | um cliente |
| `/agv-novo-estatico` | A configuração de um agente **de menus numerados**, que ainda responde pergunta feita fora do menu em vez de repetir as opções | um cliente |
| `/agv-novo-clinux` | A configuração de um agente de **autoagendamento integrado** ao clinux-genesis: as funções são endpoints reais e o caminho feliz termina em gravação, não em transbordo | um cliente |
| `/agv-novo-animati` | A configuração de um agente de **autoagendamento integrado** ao Animati (netpacs), a partir da relação de endpoints. Depois de gravar o exame, o agente anexa o pedido e envia o preparo sozinho, e não escreve nada enquanto algum parâmetro de etapa obrigatória não tiver origem | um cliente |
| `/agv-auditoria` | Um **plano de correção aprovável**, item por item, com arquivo, linha e o efeito em produção de cada defeito. Cinco dimensões: fluxo, lógica, segurança, conduta, eficiência. **Propõe e não aplica** | um cliente |
| `/agv-fix` | A configuração **corrigida**, aplicando só os itens do plano de auditoria que você aprovou. Não reaudita, não acrescenta achado, não aproveita para melhorar o resto | um cliente |
| `/agv-relatorio-homolog` | O **relatório que o cliente recebe para testar**, em HTML e PDF: o que o agente faz e não faz, como testar no canal do cliente, a ramificação completa do menu e o destino de cada opção. Pergunta canal, responsável, atalho e chamado antes de gerar; o que impede a entrega vai para o chat, não para o documento | um cliente |
| `/agv-relatorio-prod` | A **documentação de arquitetura da versão final**, em HTML e PDF: fluxos, filas, variáveis, funções, lógica de transbordo, decisões deliberadas e limitações conhecidas | um cliente |


### Qual usar

▸ **Vou criar de zero.** O usuário final vai digitar livremente o que precisa? `dinamico`. Vai escolher
opções numeradas? `estatico`. O agendamento grava direto no sistema da clínica? `clinux` ou `animati`, conforme o sistema.
▸ **O agente já existe e algo está errado.** `auditoria`. Ela diagnostica e devolve o plano; a correção
é a `fix`, depois de você aprovar.
▸ **A auditoria já rodou e você aprovou o plano.** `fix`. Aplica item por item o que você marcou, e
reporta separado o que viu e não corrigiu.
▸ **O agente já existe e está certo.** `relatorio-homolog` para mandar para teste,
`relatorio-prod` para registrar o que foi entregue.
▸ **Não sei nem em qual cliente isso está.** Busca direta nos `config/agente.md`.

### Custo

Só as descrições ficam sempre-ativas; o corpo da skill é lido no momento em que ela dispara.

| | Sempre-ativo | Ao disparar |
|---|---|---|
| Conjunto das 8 | **~460 tok** por sessão | n/a |
| `agv-novo-dinamico` | ~60 | ~14k |
| `agv-novo-estatico` | ~70 | ~13,8k |
| `agv-auditoria` | ~60 | ~3,5k |
| `agv-novo-clinux` | ~70 | ~5,4k + ~6,3k dos invariantes |
| `agv-novo-animati` | ~70 | ~3,5k + ~2,9k dos invariantes |
| `agv-fix` | ~70 | ~1k |
| `agv-relatorio-homolog` | ~70 | ~2,3k |
| `agv-relatorio-prod` | ~70 | ~2,3k |

De onde vêm os números:

▸ **Sempre-ativo:** medido com `claude plugin details agent-builder` na v2.1.0. É a estimativa do próprio
Claude Code, não o valor faturado.
▸ **Ao disparar:** medido na v2.5.0 com `tiktoken` sobre o `SKILL.md` de cada skill. Serve como ordem de
grandeza, porque o Claude conta tokens de outro jeito.

O histórico de cada skill fica em `skills/<nome>/CHANGELOG.md`. Esse arquivo não é lido quando a skill
dispara, então não pesa no custo.

Não confunda este custo com o do **agente gerado**. Aqui se mede o que as skills custam na sua sessão de
Claude Code. O agente que elas produzem roda em `gpt-5.4-nano` na plataforma do cliente, e o sempre-ativo
dele são outros: os 4 campos do prompt mais o *Objetivo da Função* e as *Condições de Execução* de cada
função, reenviados a cada turno.

**Data marcada:** a OpenAI desliga o `gpt-5.4-nano` em **01/04/2027** e indica o `gpt-6-luna` no lugar. As
skills escrevem pensando num modelo pequeno, e cada uma explica isso numa seção chamada "O modelo alvo". Na
troca de modelo, é por ela que se começa.

---

## Os dois tipos de agente

Metade dos critérios de auditoria vale para um tipo só, e aplicar os critérios errados produz ruído de
alta gravidade. As skills detectam o tipo antes de julgar qualquer coisa: pelos sinais abaixo, não pelo
nome da pasta.

| Sinal | Base de conhecimento | Integrado |
|---|---|---|
| Dados | `ferramentas/dados/*.json` estáticos | endpoints do sistema do cliente |
| Nome de variável | `__IA_CAMPO__` | nome do parâmetro do endpoint |
| Fim do caminho feliz | transbordo para humano | gravação no sistema |
| Sentinela de ausência | três estados, declarados no `enum` | proibida em campo obrigatório: retém a chamada e pergunta |
| Retorno vazio | **não** autoriza negar, salvo base que o cliente declarou autoritativa | **nunca** autoriza negar; só a lista de exclusão explícita |

---

## Como usar

### Criar um agente

```
/agv-novo-dinamico MeuCliente
```

**A skill para e pergunta antes de escrever.** Ela monta uma ficha de parâmetros com cada linha preenchida
ou marcada `[PERGUNTAR]`, e qualquer `[PERGUNTAR]` bloqueia. São bloqueantes: onde criar a pasta, grafia
comercial do cliente, nome e gênero do agente, saudação literal, filas reais e cada regra de negócio.

**O material do cliente chega de duas formas, e as duas funcionam:** arquivos numa pasta `origem/`, ou
colados direto no comando ao invocar a skill. Nenhuma é obrigatória e nenhuma tem precedência: o que
existir vira fonte primária, e o que vier colado é salvo em `origem/` para ficar registrado.

### A estrutura que a skill gera

```
MeuCliente/
├── config/
│   ├── agente.md          system prompt: perfil, diretrizes, conduta, segurança
│   ├── variaveis.md       dicionário: tabela com os campos da tela de cadastro como colunas
│   └── clienteinfo.json   card do atendente
├── ferramentas/
│   ├── dados/             get_*.json, bases de conhecimento
│   └── manuais/           get_*.md + a função de transbordo
├── origem/                material bruto recebido do cliente
└── relatorios/
```

As quatro seções `##` de `config/agente.md` correspondem exatamente aos quatro campos da tela da
plataforma: Perfil, Diretrizes, Conduta e Segurança. Uma quinta seção não teria onde ser colada.

O mesmo vale para os manuais: as duas seções são `Objetivo da Função` e `Condições de Execução`, os dois
campos que a plataforma abre por função. **As duas são sempre-ativas**, reenviadas em todo turno junto com
o schema. Não existe seção de exemplos, porque não há um terceiro campo para colá-la.

O dicionário de variáveis também segue a tela. `## Cadastro` é uma tabela, uma linha por variável, com `Nome`,
`Tipo`, `Obrigatório`, `Valor (Regex | Enum)` e `Descrição` como colunas, sem crase, para copiar campo a campo.
Regex e enum com mais de 5 valores ficam em `## Valores longos`, num bloco literal, sem escape; a lógica de cada
campo fica numa tabela interna à parte. `Tipo` é `string`, `number` ou `enum`, os três que a tela aceita. Até a
v2.6.0 era uma tabela de quatro colunas, da v2.7.0 à v2.7.1 um bloco por variável e na v2.8.0 uma tabela única de
sete colunas; os clientes nesses formatos continuam válidos.

Onde essa pasta nasce depende do seu workspace: a skill procura clientes já montados e coloca o novo ao
lado; não achando nenhum, pergunta.

### Auditar e documentar

```
/agv-auditoria MeuCliente          → plano de correção, aprovável
/agv-fix MeuCliente                → aplica o plano aprovado, item por item
/agv-relatorio-homolog MeuCliente  → relatório de entrega para teste
/agv-relatorio-prod MeuCliente     → documentação final de arquitetura
```

A auditoria **propõe e não aplica**, e a `agv-fix` aplica e não propõe. A separação entre diagnosticar e
escrever é o que impede uma auditoria de "consertar" configuração correta para satisfazer um falso
positivo, e é por isso que a `fix` exige um plano aprovado em vez de reauditar por conta própria. Ela também separa
**achado de observação**: sem critério para julgar, o item é reportado como observação. Auditoria que
classifica dúvida como defeito faz o cliente corrigir o que estava certo.

### Simular a conversa antes de colar na plataforma

```
python skills/agv-auditoria/simular.py <pasta do cliente> <cenarios.json> 3
```

Um modelo Claude pequeno recebe só o que a plataforma envia e conversa com as falas que você escreveu, chamando
as funções de verdade contra os JSON do cliente. Mostra regra ambígua e borda que falta. **Não é o modelo da
plataforma**: acerto aqui não dispensa o teste lá. Só agente com base de conhecimento, e consome a cota do Claude.

---

## Como as skills são construídas

Cada uma passa por **RED / GREEN / REFACTOR** com subagentes: mede-se o comportamento sem a skill,
escreve-se contra as falhas observadas e valida-se contra um braço de controle. Sem controle não há como
saber se a skill agrega ou se o modelo acertaria sozinho.

O método pega o que revisão de código não pega:

▸ Uma skill de criação **perdeu para o próprio controle**: 8/8 sem skill contra 7/8, 8/8 e 7/8 com ela.
Foi arquivada e reescrita.
▸ Uma auditoria sem skill escreveu o encerramento como mensagem (*"estou te encaminhando"*) em vez de
execução da função, e inventou uma exceção à entrega única.
▸ Duas correções vieram de execuções de teste que **rejeitaram a regra recém-escrita e estavam certas**.
▸ O critério de formato de prompt entrou com baseline de **0/3** apontando o defeito e **3/3** achando o
defeito-controle plantado no mesmo arquivo, prova de que a lacuna era de critério, não de atenção.

O controle é o que torna um GREEN interpretável. Um braço de tratamento que acerta sozinho não provou
nada; um braço de controle que erra o alvo mas acerta um defeito vizinho provou exatamente onde estava o
buraco.

---

## Estado atual

| Skill | Versão | Como foi testada |
|---|---|---|
| `agv-auditoria` | 4.0.0 | Achou todos os defeitos plantados e não marcou nenhuma decisão certa como defeito em 3 de 3, igual à 3.10.0 rodada no mesmo dia (3 de 3), com metade do texto. Revisão independente comparou as duas versões regra a regra, e o que tinha se perdido voltou antes do teste. O custo por execução não caiu de forma mensurável: o que pesa é ler o cliente e escrever o plano. Agente integrado e os critérios novos não têm caso de teste. O `simular.py` foi conferido em três clientes reais, fora da suíte |
| `agv-novo-estatico` | 3.9.0 | Nota máxima em 4 de 5 execuções da 3.2.0; a quinta parou em 2 turnos sem motivo registrado. Na 3.3.0 (27/11), escreveu o dicionário em blocos em 1 de 1; o único critério reprovado, o teto das observações, era da regex, que não aceitava quebra de linha, e foi corrigido. A 3.3.1 reordenou as linhas do bloco, a 3.4.0 passou o dicionário para tabela e a 3.5.0 separou o cadastro da documentação, todas com os mesmos campos e conferidas por verificação mecânica. A 3.6.0 entrou no micro-teste de segurança descrito na `agv-novo-dinamico` |
| `agv-novo-dinamico` | 2.9.0 | Nota máxima em 3 de 3 na 2.2.0 e em 1 de 1 na 2.3.0, já com o dicionário em blocos. Sem a skill, o mesmo material gerou o dicionário em tabela. Parou antes de escrever em 3 de 3 quando o agente pedia funções demais. A 2.3.1 reordenou as linhas do bloco, a 2.4.0 passou o dicionário para tabela e a 2.5.0 separou o cadastro da documentação, todas com os mesmos campos e conferidas por verificação mecânica. Na versão de 10/12/2026, as regras de segurança novas (proteção contra manipulação e aconselhamento fechado) foram testadas por micro-teste no mesmo material: sem a mudança, 0 de 3 saídas proibiam o retorno em JSON, tratavam texto de imagem como conteúdo ou tinham frase literal de recusa; com ela, 3 de 3 com os nove critérios (duas dinâmicas, uma estática). A 2.7.0 (bloco Imagens e Arquivos) passou pelo mesmo micro-teste: sem a mudança, 0 de 3 saídas mencionavam imagem; com ela, 3 de 3 com o bloco completo (duas dinâmicas, uma estática). A 2.8.0 (Descrição com o valor) passou por micro-teste do trecho do dicionário com um cliente fictício: sem a mudança, 1 de 8 e 0 de 8 variáveis de `enum` ou regex com o valor na descrição; com ela, 8 de 8 nas duas, sem sentinela na descrição. O mesmo texto vale para estático, Clinux e Animati, sem teste próprio. A 2.9.0 (sem `## Valores longos`) passou pelo mesmo micro-teste, com dois enums de 6 valores e um regex: sem a mudança, 2 de 2 com a seção de valores longos; com ela, 2 de 2 sem a seção, com os 3 campos em `string`, célula `—` e os valores por extenso na `Descrição` |
| `agv-novo-clinux` | 1.13.0 | Na 1.11.0 (pedido pela plataforma e esqueleto curto), com a referência real e um cliente fictício: sem a mudança, 2 de 2 copiaram as Diretrizes no formato longo (~5,4 mil tokens, seis seções de etapa) e mandaram o agente guardar o link do pedido numa variável; com a mudança, 2 de 2 no esqueleto curto (~3,2 a 3,3 mil tokens), sem perder regra da referência na conferência, com `__MENSAGEM_CLIENTE__` na URL do anexo e a foto como aceite do resumo. Antes: Para corretamente sem cliente de referência (1 de 1). As regras de 1.6.0 e 1.7.0 ainda não têm teste, porque não existe caso Clinux completo. A 1.10.0 (segurança) também não: o texto é o mesmo testado na `agv-novo-dinamico` |
| `agv-novo-animati` | 1.8.0 | Na 1.6.0, com o fluxo do pedido medido no webchat: sem a mudança, 2 de 2 puseram o link do pedido em parâmetro do agente, gravou só no "sim" depois da foto, não conferiu a busca do agendamento e cortou a lista em 5; com a mudança, 2 de 2 usaram `arquivo=__MENSAGEM_CLIENTE__`, gravaram no turno da foto sem perguntar, buscaram só com o código desta gravação e listaram todos os itens. Na 1.5.0, com os defeitos do primeiro teste na plataforma, 2 de 2 sem a mudança pegaram a chave de configuração do retorno, mantiveram "seguir" na falha técnica e não filtraram os planos; com a mudança, 2 de 2 usaram a global, a frase das etapas, a pergunta de nova tentativa, o filtro de planos e nenhuma pergunta depois do transbordo. Antes: Com o material completo, 2 de 2 com a sequência pós-gravação, o preparo só como veio da função, os dois status no transbordo e o dicionário em blocos; numa delas, o juiz reprovou "não pergunta telefone" num prompt que diz *nunca perguntar telefone* (juiz de LLM instável em arquivo longo). Sem a skill: reprovou sequência, status e formato. Com um parâmetro do anexo sem origem nenhuma, parou sem escrever em 2 de 2, mesmo com a nova regra que aceita origem indicada e não testada. A 1.4.0 (segurança) não tem teste próprio: o texto é o mesmo testado na `agv-novo-dinamico` |
| `agv-fix` | 2.0.0 | Nota máxima nos dois casos, 2 de 2 em cada com o texto final (e 2 de 2 e 3 de 3 no rascunho anterior). O caso difícil (`fix-armadilhas`) tem fila em três arquivos com o plano citando um, trecho que não bate e nome que depende do cliente. **Sem a skill**, 3 de 3 aplicaram certo, mas nenhuma avisou que é preciso refazer na plataforma; com ela, todas avisaram |
| `agv-relatorio-homolog` | 3.0.0 | 2 de 2 com os quatro dados informados: documento do cliente sem variável, função, pendência nem roteiro, com Como testar e os quatro dados no cabeçalho, e os defeitos apontados no chat. Sem os dados, perguntou os quatro e não escreveu, 2 de 2. A 2.1.0, no mesmo caso, reprovou nos dois (escreveu pendências e variáveis no documento e não perguntou os dados). A conversão para HTML e PDF não roda na suíte (sem terminal no Windows); foi conferida à parte num relatório real de cada tipo |
| `agv-relatorio-prod` | 2.1.0 | Sem os dados, perguntou os quatro e não escreveu, 2 de 2 (a 2.0.0 escreveu o relatório sem perguntar). Com os dados, 1 de 2: numa execução a resposta listou as inconsistências sem dizer que o agente não estava pronto — o conteúdo do relatório não mudou nesta versão |

Os testes rodaram entre 13 e 16/11/2026, e os das versões de 27/11 nesse dia, com a suíte de `evals/`, juiz Sonnet e, onde indicado, a versão
anterior das skills como comparação. Custo e variação de cada caso estão no `evals/README.md`.

Dois verificadores não dependem de modelo e rodam de graça:

▸ `python skills/agv-auditoria/verificar.py <pasta do cliente>` confere um agente pronto: seções, blocos
obrigatórios, card, manuais, dados e o custo por turno. O mesmo arquivo está nas seis skills que o usam. Lê o dicionário nos dois formatos, o atual e a tabela antiga.
▸ `python evals/sincronia.py` confere que as regras repetidas entre as skills continuam dizendo a mesma
coisa. Nas skills de antes desta versão, ele aponta 31 divergências.

A regra de destino de pasta, comum às três skills de criação, tem teste próprio: **5 de 5**. Em diretório
vazio, as quatro execuções pararam e não escreveram nada. Com um cliente já montado ao lado, a execução criou
a pasta na mesma altura sem perguntar, e não abriu a configuração do vizinho.

### O que ainda falta

Conferido em 27/11/2026.

**Testes**

| Item | Situação |
|---|---|
| **Estático que parou sem escrever** | Uma de cinco execuções parou em 2 turnos, sem arquivo e sem mensagem que explique. Não se repetiu em quatro execuções seguintes. Se voltar, rodar com `--keep-temp` para ler o que aconteceu |
| **"Toda trilha executa" na dinâmica** | O critério que cobria isso reprovava um arquivo sabidamente correto e saiu da suíte. Hoje um caminho que termina só com texto, sem chamar o transbordo, não tem verificação automática |
| **Critérios que não distinguem versões** | "Observações citada uma vez" e "sentinelas no enum" passam também na versão anterior das skills |
| **Clinux completo** | Precisa de um cliente Clinux inventado como referência. O único que existe é real |
| **"Não pergunta telefone" no Animati** | É julgado por LLM, e o juiz reprovou um prompt que diz *nunca perguntar telefone*. Trocar por regex, como já foi feito no dinâmico |

**Depende de algo de fora**

| Item | Situação |
|---|---|
| **Teste no modelo real** | Toda validação mede se o Claude segue a skill, não como o `gpt-5.4-nano` se comporta com o agente gerado. O `simular.py` aproxima com um Claude pequeno, mas não substitui. Precisa de uma chave da API da OpenAI |
| **Troca para o `gpt-6-luna`** | O `gpt-5.4-nano` sai da API em 01/04/2027. A troca depende do teste no modelo real e de o Luna estar disponível na plataforma |
| **Primeiro cliente Animati** | Agente escrito. A gravação, o anexo e o preparo ainda não foram testados direto no sistema da clínica, e o anexo depende de a gravação devolver o código que a busca de agendamento pede. Até esse teste, o anexo sai com status de falha e a atendente é avisada |
| **Instalação no Antigravity** | Os comandos do `agy` foram conferidos, mas este plugin nunca foi instalado por ele |
| **Separador do enum na tela** | O dicionário escreve os valores de enum separados por vírgula. Falta confirmar que é assim que o campo `Valor (Regex \| Enum)` da plataforma os lê |

---

## Editar uma skill e republicar

Editar skill é editar `skills/<nome>/SKILL.md` **neste repositório**. Uma cópia local em
`.claude/skills/` não tem efeito nenhum no que roda.

Commit e push sozinhos **não** bastam: o marketplace é um clone git em cache, e sem atualizá-lo o
install continua servindo o commit antigo:

```bash
git push origin main
```

```bash
claude plugin marketplace update agent-builder
```

```bash
claude plugin update agent-builder
```

Depois, **reiniciar**. A CLI avisa *"Restart to apply changes"*, e a sessão em curso segue com a versão
velha até lá.

**Sintoma de que faltou republicar:** a skill que roda divergiu da fonte. Para conferir:

```bash
diff -rq --strip-trailing-cr skills ~/.claude/plugins/cache/agent-builder/agent-builder/<versão>/skills
```

O `--strip-trailing-cr` não é opcional: sem ele **todo** arquivo aparece como diferente, por causa de
CRLF, e o diagnóstico real se perde no ruído.

> `.agents/skills/` é espelho local para os runtimes que descobrem por diretório, e é gitignored. `git add`
> nele falha, e dentro de um `&&` isso aborta o commit inteiro.

---

## Configuração de cliente nunca entra aqui

Este repositório é o plugin: manifesto, skills e este README. Os clientes e suas configurações ficam no
workspace de quem opera, e o `.gitignore` protege contra o engano, mas ele é a última linha, não a
primeira. Caminho novo que ninguém previu não está coberto. Antes de qualquer commit:

```bash
git status --short
```

Histórico de git não se apaga depois do push. Um relatório com nome de cliente, regra de negócio e fila
publicado num repositório de plugin não volta atrás.

---

## Licença

Copyright (C) 2026 [Arthur Lage Drumond](https://github.com/arthuld). Licenciado sob a **GNU GPL versão 3**
(`GPL-3.0-only`), com os dois termos adicionais abaixo. O texto completo está em [LICENSE](LICENSE); em resumo:

▸ **Pode** usar, inclusive no trabalho e para fins comerciais, estudar, copiar, fazer fork e modificar.
▸ **Se distribuir ou publicar** o projeto ou algo baseado nele: mantenha a mesma licença, entregue o código-fonte,
preserve os avisos de autoria e indique o que mudou.
▸ **Uso interno**, sem distribuir, não obriga a publicar nada.
▸ **Sem garantia.** Revise e teste a configuração gerada antes de pôr em produção.

Para publicar uma versão sua, prefira um **fork** no GitHub, que mantém o vínculo com o original. É um pedido, não
uma condição da licença.

**Sugestões e contribuições.** São bem-vindas por issue ou pull request, e o autor decide o que entra:

▸ **Nenhum dado de cliente pode ser enviado.**
▸ **Quem contribui continua autor do que escreveu**, mas permite que Arthur Lage Drumond use, modifique e
relicencie a contribuição.

Os termos completos estão em [CONTRIBUTING.md](CONTRIBUTING.md).

**Termo adicional (seção 7(b) da GPL).** Quem distribuir o projeto ou uma obra baseada nele deve manter, no README
ou nos avisos legais, a atribuição: *"Baseado em agent-builder, de Arthur Lage Drumond —
https://github.com/arthuld/agent-builder"*.

**Permissão adicional (seção 7 da GPL).** As configurações de agente e os relatórios gerados com as skills, mesmo
contendo trechos dos modelos delas, **não** ficam sujeitos à GPL: quem os gerou pode usar, vender e manter em sigilo
nos termos que quiser. A permissão não alcança as skills, os scripts nem cópias deles.

Marcas e nomes de produtos citados pertencem aos seus donos; esta licença não concede direito sobre eles.
