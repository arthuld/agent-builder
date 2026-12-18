---
name: agv-relatorio-homolog
description: Use somente quando o usuário pedir explicitamente o relatório de entrega de um agente virtual, nomeando o cliente — o de homologação (liberação para o cliente testar) ou o de produção (arquitetura da versão final) —, em HTML e PDF. Não usar para criar nem auditar agente.
argument-hint: "[cliente] [homologação | produção]"
arguments: [cliente]
disable-model-invocation: true
allowed-tools: Read, Write, Grep, Glob, Bash
metadata:
  version: "4.0.0"
---

# Relatório de Homologação e de Produção

> **Fora do Claude Code:** se o nome do cliente aparecer abaixo como variável não preenchida, use o que veio no pedido.
> Se este texto termina num aviso de corte (*truncated*), a sua **primeira ação** é abrir este `SKILL.md` e ler da
> linha do corte até o fim, antes de qualquer busca ou pergunta: as regras que faltam estão lá.

Gera o relatório de entrega do agente do cliente indicado em `$ARGUMENTS`, num **modelo único** com duas versões:

| | Homologação | Produção |
| --- | --- | --- |
| **Quando** | O agente vai para o teste do cliente | O cliente aprovou o teste |
| **Leitor** | O cliente | Quem dá manutenção no agente, inclusive meses depois |
| **Conteúdo** | Partes comuns | Partes comuns e a parte técnica |
| **Arquivo** | `Relatorio_Homologacao_<cliente>.md` | `Relatorio_Producao_<cliente>.md` |

Sai em Markdown (a fonte), HTML e PDF, no padrão visual Escallo. O modelo e o conversor `relatorio_html.py` estão
na pasta desta skill. Se um template externo contradisser este arquivo, pare e diga qual é a divergência.

## Passo 0 — Perguntar o que só o usuário sabe

A versão vem do pedido: **produção** só quando ele disser produção; em qualquer outro caso, **homologação**, sem
perguntar.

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

Leia `config/agente.md`, `config/variaveis.md` e todos os `ferramentas/manuais/*.md`. **Produção** lê também
`config/clienteinfo.json` e os `ferramentas/dados/*.json`: o documento técnico precisa substituir a leitura dos
arquivos.

## Passo 2 — Conferir o que impede a entrega (fica no chat)

Procure o que faria o agente falhar no teste ou em produção: ação de plataforma pendente (variável, fila ou função
não cadastrada) e defeito no próprio prompt (aviso de transferência escrito no texto, negrito com dois asteriscos,
manual no formato antigo, fila com grafia diferente da plataforma).

Isso vai para a **resposta no chat**, nunca para o documento. Havendo algum item, a resposta diz que o relatório
**não deve ser enviado** antes da correção e lista os itens. Nunca declare o agente pronto ou aprovado com item em
aberto.

## Passo 3 — Escrever

### Como escrever

O documento é lido por quem não participou da construção. Cada frase precisa se sustentar sozinha.

- **Comportamento observável, no presente.** "O agente pede o CPF e confere o formato", nunca "o agente deve
  pedir" nem "foi configurado para".
- **Uma ideia por frase, frases curtas.** Lista quando houver três itens ou mais; tabela quando cada item tiver
  os mesmos atributos.
- **O nome que o cliente usa.** Equipe, opção do menu e exame como aparecem para ele, não como estão na
  configuração.
- **Formal e impessoal.** Sem primeira pessoa, sem emoji, sem interjeição, sem adjetivo de propaganda
  ("robusto", "inteligente", "completo"). O menu é transcrito como o usuário o vê, com os emojis dele.
- **Todo limite com o desfecho.** "Não confirma horário; encaminha à equipe de agendamento", nunca só "não
  confirma horário".

Nas **partes comuns**, nenhum nome de função, variável, sentinela, arquivo, custo de token nem pendência de
plataforma, também na versão de produção. Na **parte técnica**, variáveis aparecem na forma de runtime
(`__IA_CAMPO__`) e funções pelo nome cadastrado.

### O modelo

Títulos e ordem são fixos: o conversor monta capa, seções e anexos a partir deles. O que está entre `«»` é
instrução, não texto do documento.

````markdown
# Relatório de «Homologação | Produção» — Agente Virtual [Nome]

| Campo | Conteúdo |
| :--- | :--- |
| **Cliente** | [Nome do cliente] |
| **Versão** | «Homologação | Produção» |
| **Atalho de teste** | `@[atalho]` |
| **Canal de teste** | [Canal informado] |
| **Chamado** | [número] |
| **Modelo** | «Estático por menu numerado | Interação livre» |
| **Data · Revisão** | DD/MM/AAAA · v1 |
| **Responsável** | [nome] |

## 1. Resumo

[Um parágrafo de três a cinco frases: o que o agente conduz, o que coleta e para quem encaminha.
Homologação fecha com "A configuração está publicada e disponível para validação em homologação."
Produção fecha com "A versão está em produção desde DD/MM/AAAA e tem N limitações conhecidas, na seção 4."]

### O agente cobre

[As demandas atendidas, numa frase.]

### O agente não faz

[O que ele não executa, cada item com o desfecho: agendar, confirmar, garantir cobertura, orientar clinicamente.
Declarar o limite evita teste com expectativa errada.]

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

«— Daqui até o Histórico de revisões, só na versão de produção. —»

## 4. Limitações conhecidas

*O que o agente não garante e o que depende de configuração fora dele.*

1. **[Limitação].** [Efeito na operação e quem resolve.]

## 5. Lógica de decisão e transbordo

*A sequência que leva a cada desfecho, do primeiro contato ao encerramento.*

1. [Passo, com a variável lida e o resultado de cada valor nas tomadas de decisão. Inclua leitura de imagem,
   mudança de demanda, falha de função e encerramento sem atendente.]

## 6. Limites de atuação e travas

*O que o agente se recusa a afirmar, deduzir ou executar, e o que faz quando falta dado.*

- **[Trava].** [O comportamento e o limite de tentativas, se houver.]

## 7. Variáveis

*Cada variável enviada à plataforma, com o comportamento efetivo de preenchimento.*

| Variável | Comportamento | Obrigatoriedade |
| :--- | :--- | :--- |
| `__IA_CAMPO__` | [O que recebe e quando; "exigido por digitação mesmo com carteirinha anexada" vale, "campo texto" não] | [Trilhas] |

## 8. Filas e encerramento

*Os destinos possíveis ao fim do atendimento e o que leva a cada um.*

| Destino | Comportamento | Quando |
| :--- | :--- | :--- |
| [Fila ou encerramento automático] | [O que acontece] | [Gatilho] |

[Valores do enum de fila que nenhum fluxo alcança, cada um com o motivo. Sem eles, a ausência é lida como
esquecimento e corrigida errado depois.]

## 9. Funções e integrações

*O papel de cada função no fluxo, e os sistemas externos consultados ou gravados.*

| Função | Papel no fluxo |
| :--- | :--- |
| `nome_funcao` | [O que ela resolve na conversa, não o conteúdo do arquivo de dados] |

## 10. Omnitags

*As etiquetas de relatório aplicadas ao atendimento.*

| Grupo | Etiqueta | Tipo | Origem do valor |
| :--- | :--- | :--- | :--- |
| [Fluxo, Serviço Demandado ou Serviço Realizado] | [Etiqueta] | [Estática ou Dinâmica] | [Variável ou evento] |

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

Elaborado por [Responsável] em DD/MM/AAAA.
````

**Homologação** omite as seções 4 a 10; o Histórico de revisões e os anexos ficam. **Produção** sem integração
externa diz isso numa linha na seção 9, e sem omnitags cadastradas diz isso na seção 10: seção vazia em silêncio
parece esquecimento.

**Ramificação (Anexo A).** A árvore inteira, dois espaços por nível: toda opção de todo submenu, com o número como o
usuário o digita. O destino vem depois de `→`, no nível mais alto em que vale para todos os ramos abaixo; o que o
agente resolve sozinho leva `→ Orientação enviada pelo agente; encerra`. O conversor desenha um cartão por opção do
menu principal: azul quando encaminha, verde quando contém "encerra".

**Interação livre.** O Anexo A vira `## Anexo A — Classificação da demanda`, uma tabela `Demanda | O que o agente
faz | Destino`, sem menu nem árvore; o passo 3 do Como testar troca "Responda com o número da opção" por "Escreva a
demanda como um paciente escreveria".

**Fica sempre de fora:** pendências de plataforma, verificações mecânicas, custo de token e a matriz de casos de
`relatorios/homologacao.md`.

## Passo 4 — Salvar e converter

Salve em `<pasta do cliente>/relatorios/` com o nome da versão, criando a pasta se não existir, e converta:

```bash
python "<diretório desta skill>/relatorio_html.py" "<pasta do cliente>/relatorios/Relatorio_<Versao>_<cliente>.md"
```

O conversor grava o `.html` e o `.pdf` ao lado do `.md`, com rodapé numerado e sem partir tabela, quadro ou cartão
entre páginas. Sem Edge ou Chrome na máquina, ele grava só o HTML e avisa: diga isso ao usuário, com a saída de
Imprimir → Salvar como PDF.

**Revisão no próprio documento.** Nova versão sobe o campo *Data · Revisão* e acrescenta uma linha ao Histórico de
revisões. **Nunca criar arquivo com sufixo** (`_FINAL`, `_v2`, ` copy`). Já existindo o relatório da mesma versão,
mostre o que muda e confirme antes de sobrescrever.

A resposta final informa os três caminhos e, separado, o que o Passo 2 encontrou.

## Common Mistakes

| Erro | Correção |
| --- | --- |
| Canal, responsável, atalho ou chamado deduzidos | Perguntar, sempre. Sem eles, parar |
| Webchat interno como canal de teste | O canal é a mídia do cliente |
| Pendência, variável ou função nas partes comuns | Pendência vai para o chat; variável e função, só na parte técnica |
| Parte técnica na versão de homologação | Seções 4 a 10 só em produção |
| Definição sem motivo | Volta como questionamento e é desfeita na manutenção |
| Só o caminho feliz na parte técnica | As travas são o que permite diagnosticar incidente |
| Ramificação só com o primeiro nível | A árvore inteira, com o destino de cada ramo |
| "Pronto" no chat com defeito aberto | Listar o defeito e dizer para não enviar ainda |
| Entregar só o Markdown | Rodar o conversor: o chamado recebe HTML e PDF |
| Criar arquivo `_v2` | Subir a revisão e acrescentar linha ao histórico |
