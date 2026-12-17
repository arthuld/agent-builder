---
name: agv-relatorio-homolog
description: Use somente quando o usuário pedir explicitamente o relatório de homologação (entrega para teste) de um cliente — o documento que o cliente recebe no chamado, em HTML e PDF, com a instrução de teste. Não usar para criar nem auditar agente.
argument-hint: "[cliente]"
arguments: [cliente]
disable-model-invocation: true
allowed-tools: Read, Write, Grep, Glob, Bash
metadata:
  version: "3.0.1"
---

# Relatório de Homologação

> **Fora do Claude Code:** se o nome do cliente aparecer abaixo como variável não preenchida, use o que veio no pedido.
> Se este texto termina num aviso de corte (*truncated*), a sua **primeira ação** é abrir este `SKILL.md` e ler da
> linha do corte até o fim, antes de qualquer busca ou pergunta: as regras que faltam estão lá.

Gera o relatório de **liberação para teste** de `$ARGUMENTS`: o documento que o **cliente** recebe no
chamado, dizendo o que o agente faz, como testá-lo e para onde cada opção leva. Sai em Markdown (a fonte),
HTML e PDF, no padrão visual Escallo.

**O leitor é o cliente.** Escreva comportamento, nunca construção: nenhum nome de função, variável,
sentinela, arquivo, custo de token nem pendência de plataforma. O que é interno vai para a resposta no chat,
não para o documento.

**Registro:** formal e impessoal. Sem emoji no texto, sem interjeição, sem primeira pessoa. O menu é
transcrito como o usuário o vê, com os emojis dele.

## Esta skill é autocontida

O modelo do relatório está inteiro aqui, e o conversor `relatorio_html.py` está na pasta desta skill (o
diretório-base informado ao carregá-la). Se existir um template externo e ele **contradisser** este arquivo,
pare e diga qual é a divergência.

## Passo 0 — Perguntar os dados de identificação

Quatro dados entram no cabeçalho e **só o usuário os fornece**:

| Dado | Observação |
| --- | --- |
| Canal de teste | A mídia do cliente — normalmente o WhatsApp dele. Nunca o webchat de teste interno |
| Responsável | Quem responde pelo chamado |
| Atalho de teste | O comando que ativa o agente em homologação, ex.: `@otto` |
| Número do chamado | A referência do chamado de entrega |

Se a mensagem do usuário não trouxer **os quatro**, pergunte os que faltam numa única mensagem e **pare**: não
leia a configuração adiante, não escreva arquivo. Nunca tire esses dados da configuração, de um relatório
anterior ou do histórico da conversa, e nunca deixe o campo vazio ou "a definir" por conta própria.

## Localizar o cliente

**Não há caminho fixo.** Descubra a pasta do cliente procurando aquela que contém `config/agente.md`:

```bash
find . -type d -name "$ARGUMENTS" | while read -r d; do [ -f "$d/config/agente.md" ] && echo "$d"; done
```

Mais de um resultado: confirme qual antes de seguir. Nenhum resultado: diga isso e pare.

## Passo 1 — Ler a configuração

Leia `config/agente.md`, `config/variaveis.md` e `ferramentas/manuais/*.md`. Extraia: nome do agente ·
modelo de fluxo · escopo e o que ele não faz · saudação e menu (ou classificação da demanda) · os dados que
cada opção pede · o destino de cada opção · as definições combinadas com o cliente.

## Passo 2 — Conferir o que impede a entrega (fica no chat)

Antes de escrever, procure o que faria o teste do cliente falhar: ação de plataforma pendente (variável,
fila, função não cadastrada), e defeito no próprio prompt (aviso de transferência escrito no texto, negrito
com dois asteriscos, manual em formato antigo, fila com grafia diferente da plataforma).

Tudo isso vai para a **resposta no chat**, nunca para o documento. Havendo algum item, a resposta diz que o
relatório **não deve ser enviado ao cliente** antes da correção, e lista os itens. Nunca declare o agente
pronto ou aprovado com item em aberto.

## Passo 3 — Escrever o Markdown, neste modelo

Os títulos e a ordem são fixos: o conversor monta capa, seções e anexos a partir deles.

````markdown
# Agente Virtual [Nome] liberado para homologação

| Campo | Conteúdo |
| :--- | :--- |
| **Cliente** | [Nome do cliente] |
| **Atalho de teste** | `@[atalho]` |
| **Canal de teste** | [Canal informado] |
| **Chamado** | [número] |
| **Modelo** | Estático por menu numerado / Interação livre |
| **Data · Revisão** | DD/MM/AAAA · v1 |
| **Responsável** | [nome] |

## 1. Resumo

[Um parágrafo: o que o agente conduz, o que coleta, para quem encaminha. Fecha com "A configuração está
publicada e disponível para validação em homologação."]

### O agente cobre

[As demandas atendidas, numa frase.]

### O agente não faz

[O que ele não executa — agendar, confirmar, garantir cobertura, orientar clinicamente — e que nesses casos
encaminha à equipe. Declarar o limite importa mais que listar o escopo: evita teste com expectativa errada.]

## 2. Como testar

1. **Abra o [canal].** Inicie uma conversa com o [canal oficial do cliente], pelo seu próprio celular.
2. **Ative o agente.** Envie `@[atalho]` como primeira mensagem. Sem o atalho, a conversa segue o
   atendimento atual, e não o agente em homologação.
3. **Navegue pelo menu.** Responda com o número da opção e siga até o fim do atendimento. Use dados
   fictícios, inclusive nas imagens de documentos.
4. **Encerre e recomece.** Ao final de cada teste, envie `/sair`. Para testar outra opção, envie
   `@[atalho]` novamente.
5. **Registre o que divergir.** Se o agente se comportar diferente do descrito neste relatório, anote a
   opção testada e o que aconteceu, e anexe o print da conversa ao chamado.

| Mensagem do sistema | Significado |
| :--- | :--- |
| Encaminhado para atendimento humano | O agente concluiu e transferiu para a equipe. Resultado esperado nas opções que terminam em encaminhamento. |
| Finalização quando resolvido | O agente concluiu sem transferir. Resultado esperado nas opções que o próprio agente resolve. |
| Timeout | A conversa ficou sem resposta pelo tempo limite e foi encerrada. Inicie um novo teste. |
| Falha | Erro na plataforma, não no agente. Registre o horário e repita o teste. |

## 3. Definições combinadas

- [O que está assim de propósito e alguém questionaria, em linguagem de comportamento. Uma linha cada.]

## Anexo A — Menu e ramificação

[Saudação e menu principal literais, em bloco de código.]

O número digitado vale para o menu que está na tela; cada submenu reinicia a numeração em 1. Quando o
destino aparece num nível, vale para todas as opções abaixo dele.

- 1 · [Opção]
  - 1 · [Subopção] → [Destino]
    - 1 · [Item]
- 2 · [Opção] → [Destino]

## Anexo B — Dados solicitados e destino

| Opção | Dados solicitados | Destino |
| :--- | :--- | :--- |
| [Opção] | [Dados, na ordem em que são pedidos] | [Equipe, ou "Encerrado pelo agente"] |

Elaborado por [Responsável] em DD/MM/AAAA.
````

**Ramificação (Anexo A).** Lista com subníveis, dois espaços por nível, **a árvore inteira**: toda opção de
todo submenu, com o número como o usuário o digita. O destino vem depois de `→`, no nível mais alto em que
vale para todos os ramos abaixo; o que o agente resolve sozinho leva `→ Orientação enviada pelo agente;
encerra`. Destino é o nome da equipe ou fila como o cliente a conhece. O conversor desenha um cartão por opção do menu
principal, com o destino à direita: azul quando encaminha, verde quando contém "encerra".

**Interação livre.** O Anexo A vira `## Anexo A — Classificação da demanda`: tabela `Demanda | O que o agente
faz | Destino`, sem menu nem árvore; o passo 3 do Como testar troca "Responda com o número da opção" por
"Escreva a demanda como um paciente escreveria".

**Fica de fora**, por ser interno: variáveis, funções, pendências de plataforma, verificações mecânicas,
custo e a matriz de casos de `relatorios/homologacao.md`.

## Passo 4 — Salvar e converter

Salve em `<pasta do cliente>/relatorios/Relatorio_Homologacao_$ARGUMENTS.md`, criando `relatorios/` se não
existir, e converta:

```bash
python "<diretório desta skill>/relatorio_html.py" "<pasta do cliente>/relatorios/Relatorio_Homologacao_$ARGUMENTS.md"
```

O conversor grava o `.html` e o `.pdf` ao lado do `.md`. Sem Edge ou Chrome na máquina, ele grava só o HTML
e avisa: diga isso ao usuário, com a saída de Imprimir → Salvar como PDF.

**Revisão dentro do documento.** Nova versão atualiza o campo *Data · Revisão*. **Nunca criar arquivo com
sufixo** (`_FINAL`, `_v2`, ` copy`): duplicar arquivo impede identificar a versão vigente.

A resposta final informa os três caminhos e, separado, o que o Passo 2 encontrou.

## Common Mistakes

| Erro | Correção |
| --- | --- |
| Canal, responsável, atalho ou chamado tirados da configuração ou de relatório anterior | Perguntar os quatro, sempre. Sem eles, parar |
| Webchat interno como canal de teste | O canal é a mídia do cliente |
| Pendência, variável ou função no documento | O documento é do cliente. Isso vai para o chat |
| Roteiro de teste no documento | A matriz é interna. O cliente testa pelo menu e pelo Como testar |
| Ramificação só com o primeiro nível | A árvore inteira, com o destino de cada ramo |
| "Pronto" no chat com defeito aberto | Listar o defeito e dizer para não enviar ainda |
| Entregar só o Markdown | Rodar o conversor: o cliente recebe HTML e PDF |
| Criar arquivo `_v2` | Atualizar a revisão do mesmo arquivo |
