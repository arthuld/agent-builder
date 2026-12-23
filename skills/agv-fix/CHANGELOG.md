# Changelog — agv-fix

- **2.0.3** — O `verificar.py` é o da `agv-auditoria` 4.3.0, e a conferência para quem está sem terminal acompanha: aviso de transferência também nos manuais, `""` nos dados, e no card o dado coletado, não toda variável.
- **2.0.2** — O `verificar.py` é o da `agv-auditoria` 4.1.0. Nenhuma regra muda aqui.
- **2.0.1** — **Uso no Antigravity e no opencode.** Aviso no topo: usar o nome do cliente que veio no pedido quando a variável não for preenchida e, se o texto chegar cortado, ler o resto do arquivo antes de tudo. Motivo: o Antigravity entrega só os primeiros 24.000 bytes da skill e não troca `$ARGUMENTS`.
- **2.0.0** — **De ~2,8 mil para ~1,1 mil tokens.** Ficou o que muda o resultado: plano e aceite, trecho conferido antes de aplicar, propagação a todos os arquivos, parada quando falta dado do cliente, conferência de ida e volta, e o que refazer na plataforma. A conferência mecânica fica com o `verificar.py`, rodado antes e depois, para separar falha nova de falha que já existia.
- **1.4.0** — O `verificar.py` reprova a variável que aponta para Valores longos sem o bloco correspondente.
- **1.3.0** — A conferência de variável declarada e ausente do card lê os três formatos do dicionário: a tabela com os campos da tela (atual), os blocos de 27/11 a 08/12/2026 e a tabela de quatro colunas anterior.
- **1.2.0** — A conferência de variável declarada e ausente do card lê os dois formatos do dicionário: blocos
  com os campos da tela e a tabela anterior a 27/11/2026.
- **1.1.0** — **Verificador único.** O Passo 4 ganha o `verificar.py`, o mesmo script da criação e da
  auditoria, para que a correção seja conferida pela mesma régua que a criou.
- **1.0.1** — **A checagem de grafia de fila passou a verificar fila real.** A anterior procurava o formato
  `Palavra_Palavra`; filas como `Chat` ou `Atendimentos Chat` não casavam, e a verificação passava sem ter
  verificado nada. Agora compara, fila a fila do ENUM, a contagem exata com a contagem sem distinção de
  caixa. Corrigida também a frase que apresentava estas verificações como "as mesmas que governam a
  criação" — são o subconjunto mecânico. O changelog saiu do `SKILL.md` para este arquivo.

- **1.0.0** — Versão inicial. Fecha o ciclo auditar → corrigir, que antes era pedido em conversa a cada
  vez. O desenho preserva a separação entre diagnosticar e escrever: recebe plano aprovado e aplica item a
  item, sem reauditar e sem acrescentar achado. O Passo 3 (round-trip antes de reestruturar) existe porque
  a pasta do cliente não está sob controle de versão, e uma reestruturação sem ele já perdeu um campo para
  sempre.
