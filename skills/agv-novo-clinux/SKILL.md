---
name: agv-novo-clinux
description: Use somente quando o usuário pedir explicitamente a criação de um novo agente virtual de autoagendamento com integração ao sistema clinux-genesis, nomeando o cliente. Não usar para auditar, documentar ou editar agente que já existe.
argument-hint: "[cliente] [dados]"
arguments: [cliente]
disable-model-invocation: true
allowed-tools: Read, Write, Glob, Grep, Bash, AskUserQuestion
metadata:
  version: "2.2.1"
---

# Criar Agente de Autoagendamento — Clinux

> **Fora do Claude Code:** se o nome do cliente aparecer abaixo como variável não preenchida, use o que veio no pedido.
> Se este texto termina num aviso de corte (*truncated*), a sua **primeira ação** é abrir este `SKILL.md` e ler da
> linha do corte até o fim, antes de qualquer busca ou pergunta: as regras que faltam estão lá.

Cria a pasta do cliente `$ARGUMENTS`. No Clinux não existe base de conhecimento estática: unidade, convênio, exame,
preço e horário são **consultas diretas a endpoints**, iguais em qualquer cliente do mesmo sistema. O que varia é
um punhado de parâmetros, os nomes de variável e as regras de negócio. Por isso o agente é **preenchido a partir
de um modelo**, não escrito do zero nem copiado de outro cliente.

Leia os três arquivos desta pasta antes de escrever:

| Arquivo | O que traz |
| --- | --- |
| `modelo-agente.md` | O prompt inteiro, com os espaços e os blocos condicionais |
| `modelo-manuais.md` | Os dois campos de cada função e o card do atendente |
| `invariantes-clinux.md` | O motivo de cada regra do modelo. É o que impede "melhorar" uma regra e trazer o defeito de volta |

**Cliente Clinux que já exista no disco não é fonte.** Não o leia para copiar: as regras de negócio são dele, os
nomes de variável são da instalação dele, e o formato pode ser anterior ao modelo.

---

## Onde criar a pasta do cliente

**Não assuma convenção de pastas.** Resolva pelo disco: busque o padrão `**/config/agente.md` por caminho
de arquivo (no Claude Code, a ferramenta `Glob`). Cada resultado é um cliente já montado, e a pasta dele é o
diretório **dois níveis acima** do arquivo.

| Estado | Ação |
| --- | --- |
| Encontrou pasta(s) de cliente | Criar ao lado. Havendo mais de um agrupamento (por modelo, por categoria), **perguntar em qual** |
| Não encontrou nada | **Perguntar onde criar.** Não inventar `Agentes Virtuais/` nem qualquer outra árvore |

A linha `destino.pasta` da ficha do Passo 0 recebe essa resposta, e é a mais bloqueante de todas: sem ela,
**não escreva arquivo nenhum** — todos moram dentro dessa pasta, então não existe "escrever o que não depende
dela". Não vale criar na raiz do diretório de trabalho "por não ter onde mais": isso é inventar árvore com
outro nome.

## Passo 0 — Perguntar o que falta. **Antes** de escrever.

O modelo já garante a estrutura. O que dá errado é **inventar dado do cliente**: supor o gênero pelo nome do agente,
propor um ENUM de omnitag, reescrever a saudação, e só listar as pendências no fim.

### A ficha de parâmetros é obrigatória, e vem antes de tudo

O material vem colado no comando e/ou em `$ARGUMENTS/origem/`. Vindo colado, salve-o verbatim em
`origem/especificacao-agente-[NomeCliente].md`. **Preencha e exiba a ficha antes de escrever qualquer arquivo.**
Toda linha tem um valor ou a marca `[PERGUNTAR]`.

```
FICHA DE PARÂMETROS — <cliente>
  destino.pasta .................. 
  cliente.grafia_comercial ....... 
  agente.nome .................... 
  agente.genero .................. 
  agente.saudacao_literal ........ 
  transbordo.filas ............... 
  transbordo.funcoes_por_fila .... 
  omnitag.enum_e_criterio ........ 
  escopo ......................... 
  funcoes.inventario ............. 
  funcoes.relacao_endpoints ...... 
  funcoes.indices_consulta ....... 
  consulta.medico ................ 
  gravacao.contrato_retorno ...... 
  plataforma.encerramento ........ 
  plataforma.anexo_e_preparo ..... 
  plano.particular_fixo .......... 
  negocio.exames_nao_realizados .. 
  negocio.pedido_obrigatorio ..... 
  negocio.preparo ................ 
  negocio.reagendamento .......... 
  negocio.lgpd_upstream .......... 
  default.corte_turno ............ 13:00
  default.limite_caracteres ...... 200
```

**Havendo qualquer `[PERGUNTAR]`, a próxima ação é perguntar ao usuário**, tudo num bloco só (no Claude Code, a
ferramenta `AskUserQuestion`). Não comece a escrever "enquanto isso".

Sem resposta depois de perguntar: escreva os arquivos que **não** dependem do dado, deixe o dependente de fora e
liste-o como pendência. Nunca preencha com palpite nem com valor de outro cliente.

**Se não houver como perguntar** — execução automatizada, ou runtime sem mecanismo de pergunta —, pare, entregue a
ficha com as linhas em aberto e as perguntas que faria, e não escreva o que depende delas. A ausência da ferramenta
de perguntar não é permissão para decidir no lugar do usuário. **Sem a relação de endpoints, nenhum arquivo é
escrito:** os nomes de variável, os manuais e as etapas saem dela.

### Bloqueantes — sem estes o arquivo nasce com dado inventado

| Dado | Por que não se deduz |
| --- | --- |
| **Grafia comercial do cliente** | Aparece na primeira mensagem que todo paciente lê. Não inventar acento, espaço ou caixa. |
| **Nome e gênero do agente** | Gênero não se deduz do nome — e ofereça a opção **neutra**, que muda o texto inteiro: sem artigo antes do nome, sem adjetivo ou possessivo flexionado ("Sou [Nome], assistente virtual"). E ter nome próprio de pessoa cria uma borda: perguntado se é humano, o agente confirma que é assistente virtual. |
| **Texto literal da saudação** | É transcrito ao pé da letra. Se o cliente não tiver um, propor e pedir aprovação — não assumir a de outro cliente. |
| **Fila(s) de transbordo** | O nome exato de cada uma. Havendo mais de uma, cada fila é uma função. |
| **ENUM de `OMNITAG`** | Os valores são por cliente. Herdar de outro grava classificação errada em silêncio — a estatística fica plausível e falsa. E **o critério**: pela modalidade, pelo tipo de agendamento? Em dúvida, qual valor? |
| **Escopo** | Exames (módulo AAGE), consultas (AAGC) ou ambos. Consultas trazem trilha de especialidade e médico, e outras funções. |
| **Inventário real de funções** | Quais estão de fato configuradas na plataforma. Autocadastro contratado? Preço exibido para particular? Cada "não" remove função e muda uma etapa. |
| **Relação de endpoints** | Para cada função: a URL com os `__VARIAVEL__` e a variável `RESPONSE_*` em que o retorno chega. **É daqui, e não do modelo desta skill, que saem os nomes de variável** — eles mudam entre instalações do mesmo Clinux (ver invariantes). Salve a relação verbatim em `origem/` e um JSON por endpoint em `ferramentas/endpoints/`, com a URL exatamente como veio e, como parâmetros, **só** os `__VARIAVEL__` dela. Função sem endpoint na relação (formulário de cadastro, tag, transbordo costumam ser recursos da plataforma) fica retida até o cliente dizer como funciona. |
| **Funções de transbordo, uma por fila** | A fila vai no nome da função, não em parâmetro. Precisa do índice e do nome de cada uma, **e do gatilho que leva a cada fila** — duas portas sem critério de escolha é pior que uma. Perguntar também o que **mais** muda por fila: profundidade da coleta antes de transbordar, e o que aparece no card. Filas diferentes costumam querer coisas diferentes. |
| **Contrato de retorno da gravação** | Campo e valores exatos que distinguem sucesso, horário ocupado e falha, e o campo do número do agendamento. Sem eles a Tabela de Retorno da Gravação é chute — e ler o campo errado faz agendamento concluído transbordar (ver invariantes). |
| **Funções da trilha de consulta** | Só quando o escopo inclui consulta. Quais funções, e **para cada uma**: reusa o endpoint da trilha de exames ou aponta para outro? Não deduzir nem um nem outro. Sem endpoint de consulta, a trilha não é escrita: consulta vira repasse, e a falta vai como pendência. |
| **Encerramento com sucesso** | Há função que encerra o atendimento depois do agendamento gravado, ou o agente só se despede? |

### Regras de negócio — perguntar sempre, nunca presumir

| Pergunta | Efeito no prompt |
| --- | --- |
| **Exames que a clínica NÃO realiza** | Vira uma lista nominal no prompt e a **única** autorização para dizer "não realizamos". Sem lista, o agente não pode negar nada — retorno vazio de função não serve como negação (ver invariantes). |
| **Quem anexa o pedido e envia o preparo** | O padrão é o agente, por duas funções dele, cada uma ligada à função de sinergia do endpoint: só assim o retorno volta à conversa (invariante 16). Pergunte o que cada uma devolve no sucesso e na falha. Se hoje quem faz é o fluxo da plataforma, depois que o agente sai, criar as duas funções **e** desligar aquela etapa vão como ação de plataforma: com os dois ligados, o paciente recebe em dobro. Se o cliente mantiver fora, ver *Anexo e preparo fora do agente*, no Passo 1. |
| **Pedido médico é obrigatório?** | Se sim: a foto ou o PDF em resposta ao resumo é o aceite e vai direto ao anexo (invariante 16), e o caminho "sem pedido" precisa de desfecho definido. |
| **Preparo** | Havendo função de preparo na relação, o agente a chama sozinho depois do anexo e envia o que ela devolveu (invariante 12). Pergunte o contrato do retorno: em que campo vem o texto ou o link, e o que vem para exame sem preparo. Sem função na relação, vale a frase da linha de preparo, em Bordas. |
| **Reagendamento e cancelamento** | Repasse com coleta mínima (padrão) ou o agente executa? Executar exige funções que o módulo não tem. |
| **Consentimento LGPD** | O padrão da categoria é tratado **a montante**: o agente não tem etapa de consentimento. Confirmar. |
| **Particular tem plano fixo?** | Se sim (ID e nome do plano particular), o particular **não** passa pela pesquisa de plano: `PLANO_ID` e `PLANO_NOME` são estáticos, e a função de planos fica só para convênio. |
| **Médico na consulta** | Escolha obrigatória ou opcional; se opcional, o valor que o endpoint aceita como "qualquer médico". Vale também para a gravação. |

### O que **parece** default e é pergunta

- Gênero do agente pelo nome dele.
- "Escopo é só exames", "a fila é uma só", "o consentimento é a montante": são o mais comum, não o deste cliente.
- Nome de variável igual ao do modelo: a unidade já foi `EMPRESA_ID` num cliente e `UNIDADE_ID` em outro.
- Disponibilidade com data e hora inicial: leia a URL. O que não está nela não se envia, e o filtro passa a ser
  feito sobre o retorno.

### Com default — assumir e informar no relatório final

| Dado | Default |
| --- | --- |
| Corte de turno | `13:00` — manhã `07:00`–`12:59`, tarde `13:00`–`18:00` |
| Limite de caracteres por mensagem | 200, com exceção para o resumo de confirmação e as listas de opções |
| Emojis | 😊 🏥 ✅ 📋 📅 📍 💳 |
| Delimitador de variável | `__NOME_DA_VARIAVEL__` |

---

## Passo 1 — Preencher o modelo

```
<pasta do cliente>/
├── config/
│   ├── agente.md              ← modelo-agente.md preenchido: 4 seções = os 4 campos da tela
│   ├── variaveis.md           ← o contrato de parâmetros dos endpoints
│   └── clienteinfo.json       ← card do atendente no transbordo
├── ferramentas/
│   ├── manuais/               ← 1 .md por função, 2 seções cada (modelo-manuais.md)
│   └── endpoints/             ← 1 .json por endpoint
├── origem/                    ← material bruto do cliente
└── relatorios/
    └── homologacao.md         ← casos de teste: cenário | resultado esperado
```

Sem `ferramentas/dados/` e sem JSON Schema: não há base estática.

1. **Endpoints.** Um JSON por endpoint em `ferramentas/endpoints/`: `nome`, `metodo`, `url` como veio na relação,
   `retorno` (a `RESPONSE_*`) e `parametros` — **só** os `__VARIAVEL__` da URL.
2. **Nomes.** Para cada `NOME_DE_VARIAVEL` do modelo, o nome na relação deste cliente. Sem correspondente na URL, a
   linha ou o parâmetro sai.
3. **Prompt.** Preencha `modelo-agente.md`, resolvendo cada `«condição»` e cada `{espaço}`. Nada se
   acrescenta por conta própria; regra do cliente que o modelo não tem vira uma linha em Etapas ou em Bordas.
4. **Manuais e card.** Pelas tabelas de `modelo-manuais.md`.
5. **Dicionário.** No formato abaixo.
6. **Homologação.** Uma linha por caso, no mínimo: cada trilha até o número do agendamento, particular, cadastro
   novo, convênio e exame não localizados, sem horário, horário ocupado, gravação sem resposta, mudança de demanda,
   repasse e pedido do "JSON completo". Com pedido obrigatório: aceite em texto, foto de outro exame, e anexo com falha seguido de outro exame e do
   fim da conversa (transbordo com a pendência). Com preparo: texto, PDF, exame sem preparo e falha. Inclua o
   teste da data com vaga já conferida no Clinux (invariante 5).

**Numeração das funções.** A plataforma registra funções por índice. Cliente com nomes já cadastrados: use-os
exatamente. Sem nomes definidos: `1_` a `N_` na ordem do fluxo, sem lacuna. Nos textos, sempre o **nome completo**,
nunca o prefixo solto (`` `7_` ``): referência curta sobrevive à renumeração apontando para a função errada.

**Uma função por fila, uma função por endpoint.** A fila vai no nome da função de transbordo, não em parâmetro. Duas
etapas com o mesmo endpoint e os mesmos parâmetros usam **uma** função: cada função é paga em todo turno.

**Pedido médico.** O modelo vê a imagem, não o link dela (invariante 16). Na URL do anexo, o token do arquivo é
trocado por `__MENSAGEM_CLIENTE__`: no JSON do endpoint, guarde a URL da relação em `url` e a nova em `url_a_cadastrar`,
e leve a troca ao relatório como ação de plataforma. O arquivo não é parâmetro do agente: `ARQUIVO_PEDIDO` fica em
`## Globais e plataforma`.

**Anexo e preparo fora do agente**, só por decisão do cliente. `«pedido»`, `«preparo»` e `«pós»` não valem, e o exame é
gravado com o aceite em texto. Quem passa a conversa ao fluxo da plataforma é o encerramento, no turno da última
gravação com sucesso: esperando a resposta do paciente, a etapa de fora não começa, e o pedido nunca é anexado. O
modelo muda nestes pontos, com este texto:

| Onde | Texto |
| --- | --- |
| Regra Crítica 3, no fim | …no mesmo turno, sem esperar o paciente, na ordem escrita nela. |
| Classificação da demanda | Nunca pedir a foto ou o PDF do pedido médico para gravar: a plataforma pede depois. {regra do cliente para quem diz que não tem o pedido} |
| Linha de sucesso da gravação | …nesta ordem: {tag}; ainda falta um agendamento pedido na conversa: só a confirmação ao paciente, sem {encerramento}; era o último: {encerramento}, sem escrever nada, porque quem envia a confirmação é a plataforma. Nunca gravar de novo. Transbordar neste turno, só se {encerramento} falhar 2× |
| Título da confirmação | Confirmação, só quando ainda falta um agendamento pedido na conversa, neste modelo e só com dados devolvidos: |
| Última linha dela | Vamos ao próximo: [NOME DO PRÓXIMO]? |
| Abaixo dela | Nunca perguntar se quer agendar mais. |
| RESUMO, no fim | Com agendamento já gravado na conversa, o número dele entra e, se for exame, que faltam o pedido e o preparo. |
| Manual da tag, no fim | Depois: a confirmação, se ainda falta um agendamento pedido na conversa; senão, {encerramento}, sem escrever nada. |
| Manual do transbordo, no fim | …no turno da gravação com sucesso, salvo falha de {encerramento}. |
| Manual do encerramento, §1 | Encerra a participação do agente, com pelo menos um agendamento gravado. Acionada no turno da última gravação com sucesso, ou quando o paciente não quer mais nada. |

A confirmação final da plataforma, com as variáveis já preenchidas, vai como ação de plataforma no relatório. Se o
cliente quiser que o agente a escreva, a chegada dela é teste da homologação: em simulação, a função saiu antes da
confirmação em 96 de 135 conversas, com cinco redações diferentes.

**Formato do `variaveis.md`.** Depois das notas de sistema, as variáveis em seções, cada uma com uma tabela:

- `## Coletadas pelo agente`, `## Repassadas de um retorno` e `## Controle`: uma linha para **toda variável que é parâmetro de alguma função** — todo `__VARIAVEL__` de URL que não é global, e `CONTATO` na busca pelo contato, que o agente envia sem o 55 do país. Um ID devolvido por uma função e
  enviado à seguinte é parâmetro dela: numa lista, só o agente sabe qual item o paciente escolheu. Os cinco
  campos da tela de cadastro como colunas — `Nome`, `Tipo`, `Obrigatório`, `Valor (Regex | Enum)`, `Descrição` —, sem crase, para copiar um a um. Regex, e enum com mais de 5 valores, não vão no campo Valor: o `Tipo` é `string`, a célula diz `—`, e os valores aceitos vão por extenso na `Descrição`, com as sentinelas que o campo aceita. `Funções` e `Origem` ficam numa tabela interna, `## Funções e origem`, depois das seções; não se colam. Pipe dentro de célula vai escapado como `\|`:

  ```markdown
  | Nome | Tipo | Obrigatório | Valor (Regex \| Enum) | Descrição |
  | --- | --- | --- | --- | --- |
  | CPF_DIGITADO | string | Sim | — | CPF do paciente, 11 dígitos, apenas números. |

  Em `## Funções e origem`:

  | Nome | Funções | Origem |
  | --- | --- | --- |
  | CPF_DIGITADO | `[função de identificação]` → `[parâmetro da URL]` | paciente |
  ```

  `Tipo` é `string`, `number` ou `enum` — a tela só aceita esses três. `enum` lista os valores separados por
  vírgula, na grafia exata; nos outros, `—`. `Obrigatório: Sim` quando o
  endpoint não funciona sem o valor. `Descrição` é uma frase com o que o campo é e o valor que recebe — em `enum`, os valores reais, sem as
  sentinelas; com formato fixo (CPF, data, hora), o formato em palavras, mesmo quando o valor vem de um retorno (a data do horário escolhido: `DD/MM/AAAA`, sem a hora) — e vai ao modelo em todo turno: nada de regra de conduta. O nome é o da relação de endpoints, sem os `__`.
- `## Só exibição` e `## Globais e plataforma`: o que uma função devolve e nenhuma recebe (nome para o paciente,
  campo do card), e o que a plataforma já tem. Não se cadastram. Uma linha por variável:
  `` - `PROCEDIMENTO_NOME` — retorno de [função] → card ``.

No topo do arquivo, as notas de sistema: proibido renomear variável (invariante 1), formato de data por endpoint e
nenhum valor de reserva em campo obrigatório (invariante 5).

---

## Passo 2 — Verificação mecânica

`python verificar.py <pasta do cliente>` roda as checagens que um script consegue fazer e mede o sempre-ativo. O
arquivo fica na mesma pasta deste `SKILL.md`. `FALHA` é correção pendente; `INFO` é ponto para conferir à mão. Sem
terminal, ou sem `tiktoken`, faça à mão e escreva *não medido* no relatório, nunca uma estimativa.

À mão, sempre:

1. Nenhum `«` nem espaço `{…}` do modelo sobrou em `config/agente.md` e nos manuais (no `clienteinfo.json`,
   chave é sintaxe), e nenhum nome de variável fora da relação em `config/` e nos manuais.
2. Toda função citada tem manual, todo manual é citado, e nenhuma referência usa só o prefixo `N_`.
3. Todo `__VARIAVEL__` de cada URL está no dicionário, e os que o agente preenche, no manual da função; todo
   `RESPONSE_*`, no manual da que o devolve.
4. A linha `Pré-requisitos:` de cada manual lista os parâmetros obrigatórios da URL que o agente preenche, e só eles
   (sem globais nem o arquivo do pedido); os opcionais, na linha própria (invariante 18).
5. Todo token do `clienteinfo.json` está declarado, e os dois arrays têm o mesmo tamanho.
6. Cada "não realiza" do prompt está ligado à lista de exclusão ou à proibição do retorno vazio. Serviço que a
   clínica presta não aparece na lista.
7. Nenhum nome, valor ou regra de outro cliente.

O comparável é o próprio modelo: preenchido, as Diretrizes ficam entre ~3 mil e ~4,5 mil tokens. Muito acima disso é
regra repetida; abaixo, regra perdida. O corte, se houver, é em prosa, nunca em regra.

---

## Passo 3 — Relatório final

1. **Tree criada**, com contagem de funções e de variáveis, e o sempre-ativo medido.
2. **Ficha preenchida**, com a origem de cada valor: informado, lido de `origem/` ou default.
3. **Pendências, por quem resolve:** as que *bloqueiam a homologação*, com o que não pode ser validado sem elas;
   *ação de plataforma* (variáveis a criar, as funções de anexo e de preparo ligadas ao agente, `__MENSAGEM_CLIENTE__` na URL do anexo, parâmetros obrigatórios no
   cadastro, permissão WEB no Clinux — o que não está liberado não retorna); e a *dúvida que não bloqueia*.
4. **Decisões que alguém vai questionar depois:** escopo, desfecho de quem não tem pedido, a foto como aceite do
   resumo, preparo dentro ou fora, e exame fora da lista de exclusão.

**Nunca fechar dizendo "pronto" com pendência de dado do cliente aberta.** Diga o que está pronto para colar e o que
não sobe até fechar a pendência.
