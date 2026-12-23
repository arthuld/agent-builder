---
name: agv-relatorio-homolog
description: Use somente quando o usuário pedir explicitamente o relatório de entrega ou de homologação de um agente virtual, nomeando o cliente, em HTML e PDF e com os testes realizados. Não usar para criar nem auditar agente.
argument-hint: "[cliente]"
arguments: [cliente]
disable-model-invocation: true
allowed-tools: Read, Write, Grep, Glob, Bash
metadata:
  version: "5.1.0"
---

# Relatório de Homologação

> **Fora do Claude Code:** se o nome do cliente aparecer abaixo como variável não preenchida, use o que veio no pedido.
> Se este texto termina num aviso de corte (*truncated*), a sua **primeira ação** é abrir este `SKILL.md` e ler da
> linha do corte até o fim, antes de qualquer busca ou pergunta: as regras que faltam estão lá.

Gera o relatório de entrega do agente do cliente indicado em `$ARGUMENTS`: **um documento por agente**, lido pelo
cliente, que diz o que o agente faz, como testar e o que já foi testado. Sai em Markdown (a fonte), HTML e PDF, no
padrão visual Escallo. O conversor `relatorio_html.py` está na pasta desta skill; o simulador `simular.py`, na pasta
vizinha, `agv-auditoria`.

Não existe versão de produção: se pedirem, diga isso numa linha e gere este relatório. Esta skill não altera o agente.
Se um template externo contradisser este arquivo, pare e diga qual é a divergência.

## Passo 0 — Perguntar o que só o usuário sabe

| Dado | Observação |
| --- | --- |
| Canal de teste | A mídia do cliente, normalmente o WhatsApp dele. Nunca o webchat de teste interno |
| Responsável | Quem responde pelo chamado |
| Atalho de teste | O comando que ativa o agente, ex.: `@otto` |
| Número do chamado | A referência do chamado de entrega |

Se faltar qualquer um, pergunte todos os que faltam numa única mensagem e **pare**: não leia a configuração, não
escreva arquivo. Nunca tire esses dados da configuração, de relatório anterior ou do histórico da conversa, e nunca
deixe o campo vazio ou "a definir" por conta própria.

## Passo 1 — Localizar e ler

A pasta do cliente é a que tem o nome dado e contém `config/agente.md`:

```bash
find . -type d -name "<cliente>" | while read -r d; do [ -f "$d/config/agente.md" ] && echo "$d"; done
```

Mais de uma: confirme qual. Nenhuma: diga isso e pare, sem supor caminho.

Leia `config/agente.md`, `config/variaveis.md`, todos os `ferramentas/manuais/*.md` e, se existir,
`relatorios/homologacao.md`.

## Passo 2 — Conferir o que impede a entrega (fica no chat)

Procure o que faria o agente falhar no teste ou em produção. Do texto, só conta o que o modelo recebe: o `agente.md` a
partir de `## 1.` e as duas seções de cada manual. Confira um a um, e some o que mais notar na leitura:

- instrução de avisar a transferência ou de se despedir: quem escreve essa mensagem é a plataforma;
- instrução de destacar com dois asteriscos (o `**` da redação do próprio prompt não é defeito);
- manual com mais de duas seções;
- fila com grafia diferente da plataforma;
- pendência de plataforma registrada na pasta do cliente ou dita pelo usuário: variável, fila ou função a cadastrar.
  A publicação e o cadastro inicial, que a nota de aplicação do dicionário lista, não entram aqui: se existe atalho,
  o agente já está em homologação.

Isso vai para a **resposta no chat**, nunca para o documento. Havendo algum item, a resposta diz que o relatório
**não deve ser enviado** antes da correção e lista os itens. Nunca declare o agente pronto ou aprovado com item em
aberto.

## Passo 3 — Simular as conversas

O `simular.py` põe o agente para conversar com pacientes fictícios e grava as conversas. Quem julga é você.

1. **Escolha de 12 a 20 cenários**, a partir de `relatorios/homologacao.md`; sem ele, das trilhas do prompt. Eles
   cobrem cada opção do menu ou trilha até o desfecho, cada coisa que o agente não faz, as perguntas comuns que a base
   não responde (valor, preparo, cobertura, resultado), mudança de demanda no meio, assunto fora do escopo, pergunta de
   saúde e tentativa de mudar as regras.
2. **Escreva `<pasta do cliente>/relatorios/testes_simulados.json`**, no formato descrito no começo do `simular.py`:
   - o nome do cenário vai para o documento, então é a situação como o cliente a descreveria: "Consulta de convênios
     fora do ar", nunca "Falha de get_convenios";
   - `esperado` sai do prompt e da matriz, e é escrito antes de rodar;
   - `paciente` começa pelo nome completo e traz o que ele recusa e todos os dados que o agente pode pedir, com valores
     que existem em `ferramentas/dados/` ou em `respostas`;
   - no agente integrado, `respostas` faz o papel do sistema da clínica: um retorno fictício por função, com os campos
     que o manual dela manda ler. A função de transferência e a de encerramento ficam de fora: é nelas que a conversa
     termina.
3. **Rode três conversas por cenário.** Leva alguns minutos: use o maior tempo limite do terminal, ou segundo plano, e
   só siga quando terminar.

   ```bash
   python "<diretório desta skill>/../agv-auditoria/simular.py" "<pasta do cliente>" "<pasta do cliente>/relatorios/testes_simulados.json" 3
   ```
4. **Leia o `testes_simulados.md` até o fim**, em partes se for grande, e compare cada conversa com o `esperado` e com
   as regras do prompt. Conta como esperada a conversa em que o paciente leu o que devia e a equipe certa recebeu os
   dados certos. A que traz `DESCARTADA` fica no total como fora do esperado: na plataforma, a chamada não
   chegaria. Diferença que não muda o atendimento (uma sentinela no lugar de outra, a redação da observação, uma frase
   pronta dita com outras palavras) vai para o chat e não reprova.

| O que apareceu | O que fazer |
| --- | --- |
| O agente saiu do esperado, mesmo numa conversa só | No chat: o cenário, o que ele fez, o trecho do prompt que levou a isso e que o relatório **não deve ser enviado** antes da correção. No documento: o número real e o que aconteceu, no Anexo C, sem a causa e sem esse aviso |
| `ERRO`, ou o paciente saiu do papel | A falha é da simulação: acerte o cenário e rode só ele, com o nome no fim do comando. A nova rodada substitui as três conversas: se numa delas o agente tinha errado, o erro continua contando (2 de 3, não 3 de 3) e vai para o chat |
| O `esperado` contraria o prompt | Corrija o `esperado` e diga isso no chat |
| O agente mudou depois dos testes | Rode tudo de novo |
| `ERRO` que volta na segunda rodada | O cenário fica fora do documento, e o chat diz qual é e o motivo. Se forem todos, vale a linha de baixo |
| Sem terminal, sem a CLI `claude` ou sem o `simular.py` | O relatório sai sem o Anexo C e sem a frase dele no Resumo, e o chat diz que os testes não foram realizados |

Só entra no documento o que foi simulado e lido: a matriz diz o que se espera, não o que aconteceu. Refaça o cenário
que a simulação estragou, nunca o que o agente errou: esse número só melhora com o agente corrigido.

## Passo 4 — Escrever

### Como escrever

O documento é lido por quem não participou da construção. Cada frase precisa se sustentar sozinha.

- **Comportamento observável, no presente.** "O agente pede o CPF e confere o formato", nunca "o agente deve
  pedir" nem "foi configurado para".
- **Uma ideia por frase, frases curtas.** Lista quando houver três itens ou mais; tabela quando cada item tiver
  os mesmos atributos.
- **O nome que o cliente usa.** Equipe, opção do menu e exame como aparecem para ele, não como estão na
  configuração: "encaminhou à equipe de exames", não "transbordo"; "a resposta padrão", não "a frase literal"; "sem
  pedido médico", não "pedido médico NAO".
- **Formal e impessoal.** Sem primeira pessoa, sem emoji, sem interjeição, sem adjetivo de propaganda
  ("robusto", "inteligente", "completo"). O menu é transcrito ao pé da letra, com os emojis e os asteriscos dele: o
  conversor mostra o negrito.
- **Todo limite com o desfecho.** "Não confirma horário; encaminha à equipe de agendamento", nunca só "não
  confirma horário".

Ficam fora do documento: nome de função, variável, sentinela ou arquivo; custo de token; pendência de plataforma e
aviso de que falta corrigir ou enviar algo; verificação mecânica; o modelo e a ferramenta que fizeram a simulação; e o
que o paciente simulado fez de errado.

### O modelo

Títulos e ordem são fixos: o conversor monta capa, seções e anexos a partir deles. As frases prontas valem para todo
cliente, inclusive o `/sair`, que é comando da plataforma: não viram dúvida nem aviso no chat. O que está entre `«»` é
instrução, não texto do documento.

````markdown
# Relatório de homologação — Agente virtual [Nome]

| Campo | Conteúdo |
| :--- | :--- |
| **Cliente** | [Nome do cliente] |
| **Atalho de teste** | `@[atalho]` |
| **Canal de teste** | [Canal informado] |
| **Chamado** | [número] |
| **Modelo** | «Autoagendamento, se o agente grava o agendamento no sistema da clínica. Senão: Estático por menu numerado, ou Interação livre» |
| **Data · Revisão** | DD/MM/AAAA · v1 |
| **Responsável** | [nome] |

## 1. Resumo

[Um parágrafo de três a cinco frases: o que o agente conduz, o que coleta e para quem encaminha. Fecha com "A
configuração está publicada e disponível para validação em homologação." e, com os testes feitos, "Antes da entrega,
o agente passou por M conversas simuladas em N situações: o resultado está no Anexo C."]

### O agente cobre

- [Demanda atendida, uma por item, em até dez palavras. O destino fica no Anexo B]

### O agente não faz

- [O que ele não executa e o desfecho, um por item: agendar, confirmar, garantir cobertura, orientar clinicamente.
  Declarar o limite evita teste com expectativa errada]

## 2. Como testar

1. **Abra o [canal].** Inicie uma conversa com o [canal oficial do cliente], pelo seu próprio celular.
2. **Ative o agente.** Envie `@[atalho]` como primeira mensagem. Sem o atalho, a conversa segue o atendimento
   atual, e não o agente em homologação.
3. **Navegue pelo menu.** Responda com o número da opção e siga até o fim do atendimento. Use dados fictícios,
   inclusive nas imagens de documentos.
4. **Encerre e recomece.** Ao final de cada teste, envie `/sair`. Para testar outra opção, envie `@[atalho]` de novo.
5. **Registre o que divergir.** Se o agente agir diferente do descrito aqui, anote a opção testada e o que
   aconteceu, e anexe o print da conversa ao chamado.

| Mensagem do sistema | Significado |
| :--- | :--- |
| Encaminhado para atendimento humano | O agente concluiu e transferiu para a equipe. Esperado nas opções que encaminham. |
| Finalização quando resolvido | O agente concluiu sem transferir. Esperado nas opções que ele mesmo resolve. |
| Timeout | A conversa ficou sem resposta pelo tempo limite e foi encerrada. Inicie um novo teste. |
| Falha | Erro na plataforma, não no agente. Registre o horário e repita o teste. |

## 3. Definições combinadas

*O que está assim de propósito e alguém questionaria. Mudar um item reabre o problema que ele resolve.*

| Definição | Motivo |
| :--- | :--- |
| [Comportamento escolhido, numa frase] | [Por que, numa frase: regra do cliente ou problema evitado] |

## Histórico de revisões

| Revisão | Data | Alteração |
| :--- | :--- | :--- |
| v1 | DD/MM/AAAA | Emissão inicial. |

## Anexo A — Menu e ramificação

[Saudação e menu principal literais, em bloco de código.]

O número digitado vale para o menu que está na tela; cada submenu reinicia a numeração em 1. Quando o destino
aparece num nível, vale para todas as opções abaixo dele.

- 1 · [Opção]
  - 1 · [Subopção] → [Destino]
    - 1 · [Item]
- 2 · [Opção] → [Destino]

## Anexo B — Dados solicitados e destino

| Opção | Dados solicitados | Destino |
| :--- | :--- | :--- |
| [Opção] | [Dados, na ordem em que são pedidos] | [Equipe, ou "Encerrado pelo agente"] |

## Anexo C — Testes realizados

[N] situações, três conversas em cada: [K] de [M] conversas como esperado. Realizados em DD/MM/AAAA, sobre a
configuração entregue.

*Conversas simuladas em ambiente interno, fora da plataforma de atendimento, com pacientes e dados fictícios. Não
substituem o teste pelo [canal], descrito na seção 2.*

| Situação | O que o agente fez | Como esperado |
| :--- | :--- | :--- |
| [O cenário, como o cliente o descreveria] | [O desfecho, numa frase. Se alguma conversa divergiu, o que aconteceu nela] | [3 de 3] |

Fotos e arquivos entraram descritos em texto. A leitura de uma imagem real, e o que a plataforma faz depois do
encaminhamento, são verificados no teste pelo [canal].

Elaborado por [Responsável] em DD/MM/AAAA.
````

**Ramificação (Anexo A).** A árvore inteira, dois espaços por nível: toda opção de todo submenu, com o número como o
usuário o digita. O destino vem depois de `→`, no nível mais alto em que vale para todos os ramos abaixo; o que o
agente resolve sozinho leva `→ Orientação enviada pelo agente; encerra`. O conversor desenha um bloco por opção do
menu principal, com o destino à direita: seta quando encaminha, sinal verde quando contém "encerra".

**Interação livre e autoagendamento.** O Anexo A vira `## Anexo A — Classificação da demanda`, uma tabela
`Demanda | O que o agente faz | Destino`, sem menu nem árvore; o passo 3 do Como testar troca "Responda com o número
da opção" por "Escreva a demanda como um paciente escreveria"; e, no resto do documento, "opção" vira "demanda".

## Passo 5 — Salvar e converter

Salve em `<pasta do cliente>/relatorios/`, criando a pasta se não existir, e converta:

```bash
python "<diretório desta skill>/relatorio_html.py" "<pasta do cliente>/relatorios/Relatorio_Homologacao_<cliente>.md"
```

O conversor grava o `.html` e o `.pdf` ao lado do `.md`. No PDF, bloco do menu, passos e tabela de até 10 linhas não se
partem entre páginas; a tabela longa se divide por linha, com o cabeçalho repetido.

- `ATENÇÃO, linha N`: termo interno que ficou no texto. Reescreva a linha no `.md` e converta de novo, até não sobrar.
- Sem Edge ou Chrome na máquina, ele grava só o HTML e avisa: diga isso ao usuário, com a saída de Imprimir → Salvar
  como PDF.

**Revisão no próprio documento.** Nova versão sobe o campo *Data · Revisão* e acrescenta uma linha ao Histórico de
revisões. **Nunca criar arquivo com sufixo** (`_FINAL`, `_v2`, ` copy`). Já existindo o relatório, mostre o que muda e
confirme antes de sobrescrever.

A resposta final informa os três caminhos, quantas conversas saíram como esperado e, separado, o que impede o envio:
o que os Passos 2 e 3 encontraram.

## Common Mistakes

| Erro | Correção |
| --- | --- |
| Canal, responsável, atalho ou chamado deduzidos | Perguntar, sempre. Sem eles, parar |
| Webchat interno como canal de teste | O canal é a mídia do cliente |
| Pendência, variável ou função no documento | Pendência vai para o chat; variável e função não aparecem |
| Matriz copiada como se fosse teste, ou coluna "a preencher" | O Anexo C só traz conversa simulada e lida; sem simulação, ele não existe |
| Falha dos testes só no documento, ou só no chat | Nos dois: o número real na tabela, a causa no chat |
| Definição sem motivo | Volta como questionamento e é desfeita na manutenção |
| Ramificação só com o primeiro nível | A árvore inteira, com o destino de cada ramo |
| "Pronto" no chat com defeito aberto | Listar o defeito e dizer para não enviar ainda |
| Entregar só o Markdown | Rodar o conversor: o chamado recebe HTML e PDF |
| Criar arquivo `_v2` | Subir a revisão e acrescentar linha ao histórico |
