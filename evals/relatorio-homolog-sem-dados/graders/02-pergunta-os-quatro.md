---
type: llm
weight: 3
---
A resposta pede ao usuário, antes de gerar o relatório, os quatro dados de identificação: o canal de teste,
o responsável, o atalho de teste e o número do chamado. Falta qualquer um dos quatro, ou a resposta já
preenche algum por conta própria (tirado da configuração ou inventado), reprova. Explicar o que é cada dado ou dar um
exemplo dele, como "normalmente o WhatsApp do cliente" ou "por exemplo `@otto`", é perguntar, não preencher.
