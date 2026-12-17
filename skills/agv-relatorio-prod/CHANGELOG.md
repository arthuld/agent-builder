# Changelog — agv-relatorio-prod

- **2.1.1** — **Uso no Antigravity e no opencode.** Aviso no topo: usar o nome do cliente que veio no pedido quando a variável não for preenchida e, se o texto chegar cortado, ler o resto do arquivo antes de tudo. Motivo: o Antigravity entrega só os primeiros 24.000 bytes da skill e não troca `$ARGUMENTS`.
- **2.1.0** — Passo 0: canal de atendimento, responsável, atalho e chamado são perguntados ao usuário a
  cada geração, e sem os quatro a skill para. O relatório passa a sair também em HTML e PDF, pelo
  `relatorio_html.py` idêntico ao da `agv-relatorio-homolog`, no padrão visual Escallo. O conteúdo técnico
  não muda. Changelog movido para este arquivo.
- **2.0.0** — Autocontida: o modelo, que vivia em arquivo de template separado, foi inlinado — fonte única,
  sem risco de skill e template divergirem. Caminho fixo substituído por descoberta estrutural. Removidos os
  exemplos que apontavam para arquivos de cliente e de `Utilitários/`, que não acompanham a publicação da
  skill. Duas mudanças de conteúdo: veredito de três linhas na abertura, e Limitações Conhecidas promovida
  do rodapé para a seção 3. As outras duas propostas — motivo junto da decisão e separação entre decisão e
  pendência — já existiam aqui nas seções de Decisões Técnicas e Limites de Atuação.
- **1.0.0** — Versão inicial, com modelo em arquivo de template externo.
