# Changelog — agv-novo-estatico

- **3.10.1** — O `verificar.py` é o da `agv-auditoria` 4.3.0: acusa menos em falso, pega mais defeitos e mede só o que se cola na plataforma. Nenhuma regra muda aqui.
- **3.10.0** — **Pergunta no meio não derruba a marcação, e a dúvida sem resposta chega à equipe.** A R12 ganha a contrapartida do atalho por texto: pergunta no meio de uma trilha é respondida e a trilha continua, mesmo que o assunto seja de outra opção do menu. A R13 vira tabela, com a saída da dúvida que nenhuma função responde, e a §2 da função que devolve convênios e exames ganha as duas linhas de leitura das listas, como na `agv-novo-dinamico` 2.10.0. Quem já disse o nome não o ouve de novo na dúvida, e, sem o nó de decisão na plataforma, a resolvida leva a fila de encerramento. A conferência sai do encerramento e ganha bloco próprio, com a saída da correção. A §1 do transbordo abre com a trava do turno da pergunta. Um bloco de coleta por mensagem, no máximo 5 dados, escrito no prompt gerado. Quem já abre com a demanda não vê o menu, e a primeira mensagem começa sempre pela saudação. Preparo de exame sai das proibições de saúde. Duas demandas na mesma conversa vão num transbordo só. A ficha pergunta o escopo incluído e o excluído, e se a lista do que o cliente faz é completa. Saem do esqueleto dois títulos que repetiam outros blocos. Motivo: nas mesmas simulações, a marcação sobrevivia a uma pergunta no meio em 10 de 20 conversas (agora, 20 de 20), a conferência era feita em 176 de 196 (agora, 167 de 170) e 193 de 230 respeitavam os 5 dados por mensagem (agora, 245 de 248). Custo: perto de 400 tokens a mais por turno no agente gerado.
- **3.9.1** — **Uso no Antigravity e no opencode.** Aviso no topo: usar o nome do cliente que veio no pedido quando a variável não for preenchida e, se o texto chegar cortado, ler o resto do arquivo antes de tudo. Motivo: o Antigravity entrega só os primeiros 24.000 bytes da skill e não troca `$ARGUMENTS`.
- **3.9.0** — **Sem `## Valores longos`.** Regex, e enum com mais de 5 valores, deixam o campo Valor: o `Tipo` vira `string`, a célula diz `—`, e os valores aceitos vão por extenso na `Descrição`, com as sentinelas. O dicionário volta a ter duas partes, `## Cadastro` e `## Regras`.
- **3.8.0** — **Descrição com o valor.** A coluna `Descrição` do cadastro passa a dizer, além do que o campo é, o valor que ele recebe: em `enum`, os valores reais, sem as sentinelas; com regex, o formato em palavras (ex.: 11 dígitos, apenas números). Os exemplos do template foram atualizados.
- **3.7.0** — **Imagens e Arquivos.** Nova R14f e bloco `### 🖼️ Imagens e Arquivos` nas Diretrizes, com a mesma formulação da `agv-novo-dinamico` 2.7.0. A formulação de `__IA_OBSERVACOES__` aceita o que o usuário enviou. Checklist com o item 30.
- **3.6.0** — **Proteção contra manipulação e aconselhamento fechado.** R31 passa a exigir os quatro itens do bloco Sem Aconselhamento, que entra no esqueleto de Regras de Segurança. Nova R31a: bloco `### 🧱 Proteção contra Manipulação` e Transparência que proíbe revelar o retorno de função em JSON, código ou nomes de campo, mesmo a pedido; linha do pedido de formato técnico no Formato da Resposta. Checklist com os itens 28 e 29. Mesmo motivo da `agv-novo-dinamico` 2.6.0.
- **3.5.0** — **Cadastro separado da documentação.** O `config/variaveis.md` passa a ter três partes: `## Cadastro`, só com os campos da tela, na ordem `Nome`, `Tipo`, `Obrigatório`, `Valor (Regex \| Enum)`, `Descrição`, sem crase; `## Valores longos`, um bloco de código literal por variável para o regex e o enum com mais de 5 valores; e uma tabela interna com `Regras` e `Funções`. Motivo: na tabela única a prosa de `Regras` alargava a linha e escondia os campos que se copiam, e o regex copiado do texto cru levava a barra de escape para a tela. Os campos não mudam.
- **3.4.0** — **Dicionário em tabela com os campos da tela.** O `config/variaveis.md` volta a ser tabela, agora com uma coluna por campo: `Nome`, `Tipo`, `Valor (Regex \| Enum)`, `Obrigatório`, `Descrição`, `Regras` e `Funções`, uma linha por variável. Pipe dentro de célula vai escapado. Os campos não mudam. Motivo: o bloco por variável tinha os campos certos e lia mal; a tabela renderizada mostra uma variável por linha, com os campos lado a lado.
- **3.3.1** — **`Regras` logo depois da `Descrição`.** No bloco de cada variável do dicionário, a linha `Regras` passa a vir
  antes de `Funções`. Motivo: quem revisa lê o que o campo é e a regra dele em sequência, sem a linha de parâmetro
  no meio. Só ordem: nenhum campo entrou ou saiu.
- **3.3.0** — **Dicionário com os campos da tela.** O `config/variaveis.md` deixa de ser tabela de quatro colunas: cada
  variável é um bloco com `Nome`, `Tipo`, `Valor (Regex | Enum)`, `Obrigatório` e `Descrição`, na ordem da tela
  de cadastro, seguidos de linhas internas. `Tipo` só aceita `string`, `number` e `enum`. Motivo: quem cadastra
  copiava a coluna de validação, em prosa, para cinco campos do formulário. `Funções` e `Regras` levam o que era
  a coluna de validação.
- **3.2.0** — **Verificador único e teto de escopo**, iguais aos da dinâmica 2.2.0: o `verificar.py` no
  Passo 4, `Bash` em `allowed-tools`, e a parada antes de escrever quando o inventário passa de 10 funções.
- **3.1.0** — **O template do manual de transbordo deixou de contradizer a R21, e `"Não coletado"` voltou a
  ter sentido próprio.** O bloco `COMPATIBILIDADE DE SCHEMA` do template ainda mandava escrever "campos
  condicionais são string livre" — o remédio antigo, que a R21 passou a classificar como defeito —, e como o
  template é o texto que se copia, a regra perdia para ele. A R6 definia `"Não coletado"` e `"Não se aplica"`
  com o mesmo sentido ("a trilha não pergunta"), diferente do modelo dinâmico e da auditoria: dois rótulos
  com uma definição fazem o modelo escolher ao acaso e o atendente ler errado. O exemplo de `enum` da R21 passou a listar as três sentinelas — faltava `"Não se aplica"`, justamente a
  mais comum num fluxo estático. Confirmado que o formulário de
  função aceita `enum`, saiu a alternativa de string livre da R21. Mesmas mudanças da dinâmica 2.1.0:
  variável de observações padrão, definida uma única vez (R5); telefone do contato fora da coleta, porque a
  plataforma o entrega em `__CONTATO__` (R5a) — saiu do bloco e do card de exemplo; linha `destino.pasta` na
  ficha; escopo declarado em R17 e R24; cabeçalho `FUNÇÃO: nome` fora do template da §2. R27a1 e R35
  alinhadas ao contrato do runtime: o sempre-ativo é §1 + §2 + schema, e a conta de fusão tem dois lados. O
  changelog saiu do `SKILL.md` para este arquivo.

- **3.0.0** — **Corrigido o contrato do runtime: a §2 do manual é sempre-ativa.** A R26 afirmava o
  contrário — que §2 e §3 eram documentação fora do alcance do modelo. São dois campos da plataforma,
  `Objetivo da Função` e `Condições de Execução`, pagos em todo turno junto com o schema; toda medição de
  sempre-ativo feita sob a premissa antiga subestimou o custo. Daí vêm: a tabela do contrato do runtime, a
  §3 removida, os manuais renomeados pelos campos de destino, e a R19 reduzida a duas armadilhas — a
  terceira ("exemplo que contradiz a regra é few-shot e vence a regra") deixou de existir junto com a §3, e
  sua premissa estava errada de todo modo, porque exemplo de manual nunca chegou ao modelo. Outras mudanças
  de comportamento: a mensagem de transferência é da plataforma e o prompt fica proibido de escrevê-la
  (R15); a R18 passa a **pedir** uma confirmação antes de executar, e a R19.1 protege apenas o defeito real
  — confirmação depois da execução, ou uma segunda confirmação; perguntas passam a ser agrupadas em blocos
  relacionados com meta de interações, por causa da cobrança por mensagem do WhatsApp (R30, que substitui a
  regra de mascaramento — removida, porque o documento fica no histórico da plataforma e é coletado sob
  consentimento); Bloco Modalidade antes do Bloco Convenio, com caminho particular explícito (R13a); coleta
  só com consumidor nomeado (R24a); e reclassificação na mudança de demanda (R14e). O Passo 5 passa a
  emitir a matriz de homologação.
- **2.2.0** — **Formato declarado: markdown para estruturar, nunca XML.** A documentação oficial não
  prescreve formato de prompt para o `gpt-5.4-nano` — o que ela exige é *ter* estrutura. Medido: trocar
  os headers por tags XML custaria +217 tokens por turno por agente (+5% do campo), sem ganho
  documentado, e o que o XML resolveria — delimitar blocos — a plataforma já resolve, porque os 4 campos
  são entradas separadas. A regra existe para impedir que a próxima revisão "melhore" o prompt para os
  blocos XML dos exemplos da documentação, que são orquestração multi-etapa do modelo frontier.
- **2.1.0** — Adequação ao `gpt-5.4-nano`. Modelo alvo declarado, com as consequências de escrita que derivam dele. Acrescentados os três blocos que faltavam no prompt gerado — **Regras Críticas** no topo das Diretrizes, **Bordas** e **Formato da Resposta** — e as regras de borda que não existiam: falha técnica com escada própria e precedência entre regras declarada. Motivo: a orientação oficial do nano pede tarefa estreita, saída fechada e nenhuma borda implícita; borda não escrita é comportamento inventado. **R21 reescrita**: a sentinela passa a ser declarada no `enum` do parâmetro, em vez de o schema ser afrouxado para acomodá-la. Com a plataforma sem `allowed_tools`, `reasoning_effort` nem modo strict, o enum é a única restrição estrutural disponível — desarmá-lo era abrir mão do último controle que não depende de o modelo obedecer.
- **2.0.0** — Reescrita autocontida. Antes, 14 regras eram citadas por número de um documento externo; numa
  medição com esse documento fora de alcance, **6 delas viraram buraco** — a taxonomia de trilhas e os
  limites de domínio foram pulados, o fallback de roteamento ficou sem destino, e o formato de quatro colunas
  do dicionário de variáveis teve de ser **adivinhado**. Agora todas estão inlinadas com numeração própria e
  o motivo junto. Acrescentada a ficha de parâmetros do Passo 0: a versão anterior produzia boas perguntas e
  assumia mesmo assim, listando na frase seguinte "o que eu assumiria por conta própria, e é chute".
  Acrescentados os esqueletos literais de cada arquivo gerado.
- **1.0.0** — Versão inicial.
