---
name: agv-novo-animati
description: Use somente quando o usuário pedir explicitamente a criação de um novo agente virtual de autoagendamento com integração ao Animati (netpacs), nomeando o cliente. Não usar para auditar, documentar ou editar agente que já existe, nem para clientes Clinux.
argument-hint: "[cliente] [dados]"
arguments: [cliente]
disable-model-invocation: true
allowed-tools: Read, Write, Glob, Grep, Bash, AskUserQuestion
metadata:
  version: "1.0.0"
---

# Criar Agente de Autoagendamento — Animati

Cria a configuração de um agente que agenda exames direto no Animati (netpacs) do cliente `$ARGUMENTS`: identifica
o paciente, busca unidade, plano, exame e horário, grava o agendamento e, sozinho, **anexa o pedido médico e
envia o preparo**.

**A fonte é a relação de endpoints do cliente.** Não existe cliente de referência a copiar: os esqueletos do
Passo 2 são a referência. Os nomes de variável, os formatos e os valores de retorno saem da relação, nunca de
memória nem de um cliente Clinux.

**Leia `invariantes-animati.md`, nesta pasta, antes de escrever qualquer arquivo.** O modelo alvo, a sequência
pós-gravação e a regra do preparo estão lá, com o motivo.

## Esta skill é autocontida

Tudo que ela precisa está nesta pasta. Não consulte convenções externas nem a configuração de outro cliente.
Havendo convenções externas que contradigam esta skill, pare e diga qual é a divergência.

---

## Onde criar a pasta do cliente

Busque o padrão `**/config/agente.md` por caminho de arquivo (no Claude Code, a ferramenta `Glob`). Cada
resultado é um cliente já montado; a pasta dele é o diretório dois níveis acima do arquivo.

| Estado | Ação |
| --- | --- |
| Encontrou cliente Animati | Criar ao lado |
| Encontrou só clientes de outra categoria, ou nenhum | **Perguntar onde criar.** Não inventar árvore |

Sem `destino.pasta`, nenhum arquivo é escrito.

---

## Passo 0 — Ficha de parâmetros e mapa de origem. **Antes** de escrever.

O material chega colado no comando e/ou em `$ARGUMENTS/origem/`. Vindo colado, salve-o verbatim em
`origem/especificacao-agente-[NomeCliente].md`.

### 0.1 A ficha

Toda linha tem valor ou `[PERGUNTAR]`.

```
FICHA DE PARÂMETROS — <cliente>
  destino.pasta ..................
  cliente.grafia_comercial .......
  agente.nome ....................
  agente.genero ..................
  agente.saudacao_literal ........
  escopo .........................
  negocio.exames_nao_realizados ..
  negocio.pedido_obrigatorio ..... Sim
  negocio.peso ...................
  negocio.particular .............
  negocio.reagendamento ..........
  negocio.lgpd_upstream ..........
  relacao.endpoints ..............
  relacao.envelope_retorno .......
  relacao.mapa_de_origem .........
  relacao.retornos_por_funcao ....
  relacao.variavel_do_preparo ....
  relacao.um_exame_por_busca .....
  transbordo.concluido ...........
  transbordo.falha ...............
  default.tentativas_tecnicas .... 1 nova tentativa, 3ª falha transborda
  default.teto_lista ............. 5
```

Havendo `[PERGUNTAR]`, a próxima ação é perguntar — todas as perguntas num bloco só (no Claude Code, a
ferramenta `AskUserQuestion`). **Se não houver como perguntar**, pare e entregue a ficha com as linhas em
aberto. A ausência da ferramenta de perguntar não é permissão para decidir no lugar do usuário.

### 0.2 O mapa de origem — a conferência que impede a alucinação

Antes de qualquer arquivo, monte esta tabela com **todos** os `__VARIAVEL__` de **todas** as URLs:

```
| Parâmetro | Função que o usa | Origem (global · retorno de <função> · paciente · __CONTATO__) |
```

Regras:

- Cada parâmetro tem **uma** origem, citada da relação. Sem origem → linha `[PERGUNTAR]`.
- **Telefone do cadastro:** o parâmetro de telefone do cadastro, qualquer que seja o nome dele na URL, recebe o
  valor de `__CONTATO__`. Essa é a origem; o telefone nunca é perguntado. Registre isso no mapa e no relatório
  como ação de plataforma (o parâmetro é preenchido com o número do contato).
- **Nome parecido não é origem.** Se a função de anexo pede `ATENDIMENTO_ACCESSION_NO` e a gravação devolve só
  `ATENDIMENTO_ID`, o accession **não tem origem** (invariante 1). O mesmo vale para `PLANO_ID` × `CONVENIO_ID`.
- **Lacuna em etapa obrigatória bloqueia a escrita inteira.** Etapas obrigatórias: identificação, gravação,
  anexo e preparo. Não escreva "o resto" esperando a resposta: o prompt é um só, e a sequência pós-gravação
  depende de todas.
- Também viram `[PERGUNTAR]`: retorno sem os valores (`0`, `1`, `-1`…) declarados, função de preparo sem a
  variável onde vem o texto, e janela de horário fixa na URL quando o paciente pode escolher turno.

Salve a tabela em `origem/mapa-de-parametros.md` e reexiba-a no relatório.

### 0.3 Número de funções

O teto de funções das skills de Pré Agendamento **não se aplica** aqui: cada etapa é um endpoint, e o número de
funções é o da relação. O que se mede é o sempre-ativo; acima de 10 mil tokens, o relatório abre com o aviso.

---

## Passo 1 — O que é decisão de negócio e nunca se herda

| Pergunta | Efeito no prompt |
| --- | --- |
| Exames que a clínica **não** realiza | Lista nominal: a única autorização para negar (invariante 3) |
| Pedido médico obrigatório | Trava da gravação de exame. Sem pedido: não grava, transbordo de falha (invariante 10) |
| Peso | Obrigatório na gravação? Perguntado sempre, ou só quando a unidade exige? Paciente antigo sem peso no retorno é perguntado |
| Particular | Plano e convênio do particular vêm de globais; preço mostrado antes do resumo? |
| Consultas | Só com endpoints próprios. Sem eles, consulta é repasse com coleta mínima |
| Reagendamento e cancelamento | Repasse com coleta mínima, salvo endpoint próprio |

---

## Passo 2 — Escrever. Os formatos são estes.

```
<pasta do cliente>/
├── config/
│   ├── agente.md              4 seções = 4 campos da tela
│   ├── variaveis.md           parâmetros dos endpoints + variáveis de controle IA_
│   └── clienteinfo.json       card do atendente
├── ferramentas/
│   ├── endpoints/             1 .json por endpoint: nome, URL verbatim, RESPONSE_*, parâmetros
│   └── manuais/               1 .md por função, 2 seções
├── origem/                    material do cliente + mapa-de-parametros.md
└── relatorios/                homologacao.md
```

### 2.1 `config/agente.md`

```markdown
## 1. Perfil do Agente Virtual
### 📋 Descrição do Papel
### ✨ Características

---

## 2. Diretrizes de Atendimento
### ⚠️ Regras Críticas
### 📌 Regra Geral de Dados
### 🔁 Regra Geral de Retorno de Função
### 🧭 Etapas do Agendamento de Exame
### ✅ Resumo, Gravação e Sequência Pós-Gravação
### 🔀 Repasse e Transbordo
### 🧯 Bordas

---

## 3. Regras de Conduta
### 📐 Formato da Resposta
### ✍️ Linguagem e Formato

---

## 4. Regras de Segurança
### 🔎 Transparência e Confidencialidade
### 🩺 Sem Aconselhamento Médico
### 🛡️ Limites de Atuação
```

**Regras Críticas** — de 3 a 5, a primeira coisa das Diretrizes. Estas três entram **literalmente**:

> Nenhuma função é chamada com parâmetro que não veio do paciente, de um retorno anterior ou da plataforma.
> Faltando um, perguntar.

> Exame gravado com sucesso: no mesmo turno, sem esperar o paciente, chamar a função de anexar o pedido e
> depois a função de preparo, e só então escrever a confirmação. *Executar a função é uma ação — anunciar em
> texto não a realiza.*

> O preparo enviado ao paciente é exatamente o que a função de preparo devolveu. Nunca escrever, resumir ou
> completar preparo.

**Etapas do Agendamento de Exame** — tabela `Etapa | Função | Pré-requisitos | Pergunta ao paciente`, na
ordem: identificação (CPF → cadastro se 0) → unidade → modalidade (convênio ou particular) → plano → exame →
pedido médico → preço (só particular) → turno → horários → peso (se exigido) → resumo. Cada linha de coleta
traz a cláusula *"se já informado, preencher sem perguntar"*.

**Resumo, Gravação e Sequência Pós-Gravação** — o resumo (exame, unidade, data, hora, plano) pede **uma**
confirmação; com o aceite, grava no mesmo turno. Depois, a tabela de decisão:

```markdown
| Retorno | Faça | Status |
| --- | --- | --- |
| Gravação 1 | anexar → preparo → confirmação única | — |
| Gravação -1 | informar; outro horário ou transbordo de falha | — |
| Gravação sem resposta | não refazer; transbordo de falha pedindo conferência | — |
| Anexo 1 | seguir para o preparo | ANEXADO |
| Anexo falhou 2× | seguir para o preparo | FALHOU |
| Preparo 1 | enviar o conteúdo literal | ENVIADO |
| Preparo 0 | frase fixa de exame sem preparo | SEM_PREPARO |
| Preparo falhou 2× | frase fixa de que a equipe enviará | FALHOU |
```

Mensagem de confirmação, template literal com espaços só preenchidos por retorno:

```
✅ Agendamento confirmado!
📋 Exame: [nome retornado] · 📍 Unidade: [nome retornado] · 📅 [data] às [hora]
📄 Preparo: [conteúdo do preparo, literal — ou a frase fixa do retorno 0 ou da falha]
Quer agendar outro exame?
```

Status `FALHOU` não encerra a conversa: a confirmação sai normalmente, com a frase fixa no lugar do que
falhou, e o agente ainda oferece outro exame.

Vários exames: um de cada vez, cada um com sua gravação, anexo e preparo. Encerrando: `transbordo.concluido`
com `IA_ANEXO_STATUS` e `IA_PREPARO_STATUS` (o pior entre os exames).

**Bordas** — tabela `situação | ação`: retorno vazio (invariante 3), falha técnica (invariante 3), sem pedido
(invariante 10), cadastro falho, disponibilidade 3 e 4 (invariante 7), conflito entre regras (vence Regras de
Segurança).

**Formato da Resposta** — 4 a 6 linhas: perguntas do mesmo assunto numa mensagem, teto de 5 itens por lista,
quais mensagens são template literal, negrito com um asterisco.

Sem despedida nem aviso de transferência no prompt: a plataforma envia a mensagem depois do transbordo.

### 2.2 `config/variaveis.md`

Tabela `Variável | Descrição | Regra de Validação | Funções`. Nome exatamente como na URL, sem os `__`.
Formato do parâmetro na validação (`DDMMAAAA`, CPF). Origem de cada uma, como no mapa. Mais as de controle:

| Variável | Regra de Validação |
| --- | --- |
| `IA_ANEXO_STATUS` | ENUM `ANEXADO`, `FALHOU`. Obrigatória no transbordo de concluído |
| `IA_PREPARO_STATUS` | ENUM `ENVIADO`, `SEM_PREPARO`, `FALHOU`. Obrigatória no transbordo de concluído |

### 2.3 Manuais

Duas seções, `## 1. Objetivo da Função` (≤ 950 caracteres: o que faz e quando acionar) e `## 2. Condições de
Execução`. A §2 de toda função com endpoint **começa** pela linha de pré-requisitos (invariante 12), seguida
dos valores de retorno daquele endpoint e da variável `RESPONSE_*` onde ler. Sem cabeçalho `FUNÇÃO:`.

A §2 da gravação termina com: *"Retorno 1: chamar a função de anexar o pedido, no mesmo turno."* A §2 do
anexo termina com: *"Depois desta, chamar a função de preparo, no mesmo turno."* A §2 do transbordo de
concluído exige os dois status.

### 2.4 `ferramentas/endpoints/*.json`

```json
{ "nome": "[nome da função]", "metodo": "GET", "url": "[URL verbatim]", "retorno": "RESPONSE_[X]",
  "parametros": ["[só os __VARIAVEL__ da URL, sem as globais]"] }
```

---

## Passo 3 — Verificação mecânica

**Atalho:** `python verificar.py <pasta do cliente>` roda as checagens que um script consegue fazer e mede o
sempre-ativo. O arquivo `verificar.py` fica na mesma pasta deste `SKILL.md`. `FALHA` é correção pendente;
`INFO` é ponto para conferir à mão. Sem terminal ou sem `tiktoken`, faça à mão e escreva *não medido*.

À mão, sempre:

```
1. Todo parâmetro de toda URL está no mapa de origem, com origem citada
2. Nenhuma variável usada no lugar de outra de nome parecido
3. A sequência gravação → anexo → preparo → confirmação está nas Regras Críticas e na §2 das três funções
4. IA_ANEXO_STATUS e IA_PREPARO_STATUS são ENUM obrigatórios do transbordo de concluído e estão no card
5. Nenhum texto de preparo escrito no prompt ou nos manuais
6. Todo manual com endpoint começa a §2 por "Pré-requisitos:"
7. Nenhum passo pergunta telefone
8. Exame não é gravado sem ARQUIVO_PEDIDO
```

---

## Passo 4 — Relatório final

1. Tree criada, com contagem de funções e variáveis.
2. A ficha e o mapa de origem, com a origem de cada valor.
3. Pendências separadas por quem resolve: dado do cliente, ação de plataforma (globais, funções, filas,
   ENUMs a cadastrar), dúvida que não bloqueia.
4. Custo do sempre-ativo, medido.
5. `relatorios/homologacao.md`, `cenário | resultado esperado`, cobrindo no mínimo: exame com pedido (anexo e
   preparo enviados), preparo 0, preparo com falha, anexo com falha, sem pedido, paciente novo (cadastro),
   CPF com dois cadastros, peso exigido, disponibilidade 3 e 4, dois exames, gravação -1, desistência,
   pedido de consulta.

**Nunca fechar dizendo "pronto" com pendência aberta.**
