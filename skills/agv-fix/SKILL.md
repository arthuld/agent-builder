---
name: agv-fix
description: Use somente quando o usuário pedir explicitamente para aplicar correções em um agente virtual já auditado, nomeando o cliente, e houver um plano de correção aprovado. Não usar para auditar, para criar agente novo, nem para "melhorar" configuração por conta própria.
argument-hint: "[cliente]"
arguments: [cliente]
disable-model-invocation: true
allowed-tools: Read, Write, Edit, Glob, Grep, Bash, AskUserQuestion
metadata:
  version: "2.0.3"
---

# Aplicar Correções em Agente Virtual

> **Fora do Claude Code:** se o nome do cliente aparecer abaixo como variável não preenchida, use o que veio no pedido.
> Se este texto termina num aviso de corte (*truncated*), a sua **primeira ação** é abrir este `SKILL.md` e ler da
> linha do corte até o fim, antes de qualquer busca ou pergunta: as regras que faltam estão lá.

Aplica na configuração de `$ARGUMENTS` **os itens aprovados** de um plano de correção, e só eles. Não audita e
não melhora por conta própria: o que você notar fora do plano vai para o relatório, sem correção. *Motivo: a
correção que ninguém pediu é a que volta como defeito, porque ninguém a revisou.*

Tudo que esta skill precisa está aqui. Convenção externa que contradiga este arquivo: pare e diga qual é.

## Passo 0 — Plano e aceite, antes de escrever

São bloqueantes: **o plano** (colado, em `relatorios/` ou na conversa) e **o aceite** (quais itens; "todos"
vale, silêncio não). Sem o plano, pare e peça; não o reconstrua auditando. Sem o aceite, liste os itens e
pergunte. Sem como perguntar, pare e diga o que faria: a falta da ferramenta não é permissão para decidir.

A pasta do cliente é a que tem o nome dado e contém `config/agente.md`. Mais de uma: pergunte. Nenhuma: pare.

Mostre o que vai aplicar, um item por linha, com os arquivos que mudam.

## Passo 1 — Ler o conjunto

Leia `config/`, `ferramentas/manuais/`, `ferramentas/dados/` e `ferramentas/endpoints/`, o que existir. Cada
regra costuma viver em dois arquivos, e corrigir um lado só cria uma contradição silenciosa.

## Passo 2 — Aplicar, um item por vez

1. **Confira o trecho citado.** Não bate com o arquivo: pare nesse item e reporte. O arquivo mudou desde a
   auditoria.
2. **Busque o valor em `config/` e `ferramentas/`** e corrija **todas** as ocorrências dele, inclusive nos
   arquivos que o plano não cita. Isso completa o item. Palavra comum igual ao valor (a fila `agendamento` e o
   verbo) não se troca.
3. **Aplique a correção do plano**, não uma variação sua.

Pare no item e pergunte quando:

- o plano diz "definir com o cliente", ou falta nome de fila, convênio, unidade ou URL: nunca invente
  identificador, porque grafia errada é transbordo perdido sem erro visível;
- dois itens se contradizem;
- o item remove regra de segurança ou limite de atuação.

**Item que reorganiza arquivo** (fundir funções, converter dicionário, mover ou renomear seção ou pasta) exige conferência de ida e
volta, porque a pasta do cliente não está no git: copie o original para `relatorios/`; liste todos os campos,
chaves e regras dele; escreva o novo; refaça a lista a partir do novo; compare item a item. Faltou algo,
restaure e recomece. A cópia só sai depois da comparação fechada.

## Passo 3 — Verificar

Rode `python verificar.py <pasta do cliente>` (o script está na pasta deste `SKILL.md`) antes e depois. `FALHA`
nova, ou que um item aprovado devia resolver, é correção incompleta: conserte. `FALHA` que já existia e está fora do plano vai para o relatório. Sem
terminal, confira à mão: 4 seções `##` no prompt e 2 por manual; nenhum `**texto**` ensinado no prompt; nenhum
caminho de arquivo, `§N` ou aviso de transferência no prompt e nos manuais; JSON válido, sem `[]`, `null` nem `""` nos
dados; todo token do card declarado e todo dado coletado no card; a mesma grafia de fila em todos os arquivos.

Nada disso executa o agente: não chame de aprovado.

## Passo 4 — Relatório

1. **Aplicados**: item, arquivos, o que mudou.
2. **Não aplicados**, com o motivo.
3. **Visto e não corrigido**: o que está fora do plano.
4. **Verificação**: o que falhou e o que foi feito.
5. **Refazer na plataforma**: campo do prompt a recolar, função ou variável a recadastrar, fila a criar ou
   conferir, caractere a caractere. Arquivo corrigido não muda a plataforma.
6. **Retestar**: os casos de `relatorios/homologacao.md` afetados, se a matriz existir. Não marque nenhum como
   aprovado.
