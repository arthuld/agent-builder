# Changelog — agv-relatorio-homolog

- **4.0.0** — **Um modelo só para homologação e produção.** A `agv-relatorio-prod` foi fundida aqui: homologação é o padrão e produção sai quando o pedido disser, e a de produção acrescenta a parte técnica (limitações, lógica de decisão, travas, variáveis, filas, funções, omnitags) às partes comuns. Decisões técnicas e definições combinadas viram uma tabela `Definição | Motivo` nas duas; o Veredito vira o Resumo, e "Fluxos e navegação" sai, porque repetia os anexos. Nova seção "Como escrever". O conversor repete o cabeçalho das tabelas na página seguinte, não parte título, quadro, cartão nem linha de tabela entre páginas, numera as páginas no rodapé e deixa de transformar `__IA_CAMPO__` em itálico. Histórico da antiga `agv-relatorio-prod`: 2.1.1 aviso para Antigravity e opencode; 2.1.0 perguntar os quatro dados e sair em HTML e PDF; 2.0.0 versão inicial da reescrita.
- **3.0.1** — **Uso no Antigravity e no opencode.** Aviso no topo: usar o nome do cliente que veio no pedido quando a variável não for preenchida e, se o texto chegar cortado, ler o resto do arquivo antes de tudo. Motivo: o Antigravity entrega só os primeiros 24.000 bytes da skill e não troca `$ARGUMENTS`.
- **3.0.0** — **O relatório passa a ser do cliente, em HTML e PDF.** Novo Passo 0: canal de teste,
  responsável, atalho e chamado são perguntados ao usuário a cada geração, e sem os quatro a skill para. O
  documento troca veredito, pendências, variáveis, bases e matriz por: capa com identificação, resumo com o
  que o agente cobre e não faz, Como testar (canal do cliente, `@atalho`, `/sair`, mensagens do sistema),
  definições combinadas, Anexo A com a ramificação completa do menu, desenhada em um cartão por opção principal com o destino em
  etiqueta azul (encaminha) ou verde (encerra), e Anexo B com dados e destino.
  Pendência e defeito vão para a resposta no chat, com o aviso de não enviar antes de corrigir. O
  `relatorio_html.py`, idêntico ao da `agv-relatorio-prod`, converte o Markdown para HTML no padrão visual
  Escallo e, com Edge ou Chrome, para PDF. Changelog movido para este arquivo.
- **2.1.0** — A seção 11 passa a trazer a **matriz de teste**, lida de `relatorios/homologacao.md` em vez de
  reconstruída a partir do prompt. Sem ela o relatório dizia "liberado para teste" sem dizer o que testar
  nem qual era o resultado esperado, e a verificação mecânica da criação acabava lida como aprovação.

- **2.0.0** — Autocontida: o modelo do relatório, que vivia em arquivo de template separado, foi inlinado —
  fonte única, sem risco de skill e template divergirem. Caminho fixo de pasta substituído por descoberta
  estrutural. Quatro mudanças de conteúdo, vindas da leitura de uma saída real (11 linhas de tabela, 19
  itens de lista, zero parágrafo de prosa): veredito de três linhas na abertura; pendências promovidas do
  rodapé para a seção 3; coluna de motivo na tabela de trilhas; e separação entre pendência e decisão
  deliberada, que antes se confundiam na mesma lista.
- **1.0.0** — Versão inicial, com modelo em arquivo de template externo.
