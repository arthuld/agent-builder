# Changelog — agv-auditoria

- **4.2.0** — **A simulação vale para as duas categorias, e o paciente responde ao que o agente perguntar.** O `simular.py` só aceitava falas fixas: bastava o agente mudar a ordem das perguntas para a conversa seguir sem sentido, e agente integrado era recusado. Agora cada cenário tem a primeira fala e a descrição do paciente, que um segundo modelo interpreta; o arquivo traz o que o sistema da clínica devolveria, inclusive falha técnica e valor diferente na segunda chamada; valor fora do enum, obrigatório vazio e função que não existe, que a plataforma descarta sem avisar, saem marcados; e as conversas ficam num `.md` ao lado do arquivo, com a versão do agente testada. A ficha do paciente começa pelo nome completo, exigido antes de rodar, e conversa em que ele sai do papel é refeita: a CLI mostra ao modelo a pasta e o e-mail do usuário do computador, e sem nome na ficha ele se apresentava com o nome real, 6 de 24 → 0 de 96. O paciente também passou a manter a recusa escrita na ficha: aceitava o que devia recusar em 7 de 24 → 3 de 48. O agente é sempre avisado de como a foto chega: quando o paciente mandava uma que o cenário não previa, ele dizia que a imagem não tinha chegado, em 4 de 28. A variável da plataforma, como `__CONTATO__`, é trocada pelo valor também nos manuais. Corrigida a leitura do dicionário dos agentes integrados: célula com várias funções dava parâmetro só à última, a coluna `Origem` virava parâmetro, a coluna `Parâmetro` não era lida, e `finalizar_…` não encerrava a conversa. O formato antigo, só com falas, continua valendo. Teste em `evals/simular_teste.py`.
- **4.1.0** — **Critérios para os defeitos que as simulações mostraram.** Dúvida sem resposta que fecha como resolvida, e função de convênios e itens que não diz que convênio na lista não é exame coberto; bordas incompletas; proibição ou instrução sem saída escrita; sobra do modelo no texto (`«»`, `{`, `[PERGUNTAR]`); lista cortada e link do preparo em mensagem separada, no Integrado; preparo de exame dentro das proibições de saúde; coleta inteira numa mensagem só. A linha Blocos passa a valer também para o Integrado, onde o formato anterior sai como `INFO`. O `verificar.py` confere a frase de recusa, a sobra do modelo, a lista cortada, o link separado e a ordem anexo → preparo nas duas integrações, mostra o custo por turno com os parâmetros das funções, e deixa de dar quatro alarmes falsos: máscara de CPF lida como negrito, telefone que vem de `__CONTATO__`, frase que proíbe negar lida como negativa, e variável fora do card no Integrado. Motivo: em cinco auditorias por defeito, sem os critérios nenhuma apontou a borda que faltava, a proibição sem saída nem a cobertura; com eles, 5, 5 e 4. A instrução vaga ("se necessário, pedir mais detalhes") foi apontada em 2 de 5.
- **4.0.1** — **Uso no Antigravity e no opencode.** Aviso no topo: usar o nome do cliente que veio no pedido quando a variável não for preenchida e, se o texto chegar cortado, ler o resto do arquivo antes de tudo. Motivo: o Antigravity entrega só os primeiros 24.000 bytes da skill e não troca `$ARGUMENTS`.
- **4.0.0** — **Metade do tamanho (~7,6 mil → ~3,6 mil tokens), com os mesmos critérios.** O que o `verificar.py` confere virou uma tabela só, que também serve de lista para quem está sem terminal; saíram os comandos em shell equivalentes, os erros comuns que repetiam os passos e o histórico de formatos. Critérios novos: desfecho de borda escrito por inteiro, nada de pedir ao modelo que conte ou continue numeração, e saudação para quem já abre com a demanda — os três vieram de falhas vistas em simulação. Passo opcional de simulação de conversa, com o `simular.py`. O plano lista todos os arquivos em que o valor aparece. O `verificar.py` passa a apontar fila com caixa ou acento diferente entre os arquivos. Enum com mais de 5 valores em `string` deixa de ser achado, alinhado às skills de criação.
- **3.10.0** — Dicionário com `## Valores longos` (08 a 16/12/2026) passa a ser formato anterior, achado de migração; os valores longos agora vão na `Descrição`.
- **3.9.0** — `Descrição` sem o valor que o campo recebe (valores do `enum`, formato do regex) passa a ser achado de prioridade baixa na linha **Dicionário com os campos da tela**.
- **3.8.0** — Segurança ganha a linha **Leitura de imagem e arquivo** (só Base de conhecimento): falta do bloco Imagens e Arquivos, ou bloco sem confirmação do lido, sem perguntar de quem é o documento, ou sem proibir comentar o que é clínico. No Integrado, a regra continua nos invariantes de cada integração.
- **3.7.0** — Segurança ganha a linha **Proteção contra Manipulação** — texto de imagem ou arquivo como instrução, falta de frase literal de recusa, Transparência que não fecha JSON ou nomes de campo, fila ou status alteráveis a pedido — e a linha de domínio regulado passa a reprovar o bloco só genérico: sem avaliar ou recomendar, sem frase literal, sem orientação de urgência em saúde.
- **3.6.0** — O formato atual do dicionário passa a ter o cadastro em tabela própria, com `Obrigatório` logo após `Tipo`, e regex e enum longo em `## Valores longos`. O `verificar.py` reprova a variável que aponta para Valores longos sem o bloco correspondente.
- **3.5.0** — O formato atual do dicionário passa a ser a tabela com os campos da tela como colunas. Tabela de quatro colunas (até 27/11/2026) e blocos por variável (27/11 a 08/12/2026) são achado de migração, de prioridade baixa. O `verificar.py` lê os três formatos e confere os campos da tela linha a linha.
- **3.4.0** — Lê os dois formatos do dicionário (blocos com os campos da tela e a tabela anterior a 27/11/2026)
  e reporta a tabela como achado de migração, de prioridade baixa. A confirmação de categoria passa a usar a
  pasta `ferramentas/endpoints/`, porque o Animati também nomeia com `IA_` o que o agente coleta. O
  `verificar.py` confere os cinco campos de cada bloco e não quebra mais com a saída redirecionada no Windows.
- **3.3.0** — **Verificador único.** O Passo 3 ganha o `verificar.py`, o mesmo script da criação e da
  correção. Antes, as três skills tinham três listas de checagem diferentes, e um agente podia ser criado sob
  uma regra e auditado sem ela. O script detecta a categoria, separa `FALHA` de `INFO` e mede o sempre-ativo.
  Os comandos em shell continuam como alternativa.
- **3.2.0** — **Retorno vazio deixou de ser julgado ao contrário da criação, e a auditoria passou a conhecer
  três regras que a criação ganhou.** A tabela de categorias dizia que, em Base de conhecimento, vazio "pode
  indicar ausência na base", e o critério de negativa ancorada era só de agente Integrado; as skills de
  criação dizem que vazio nunca autoriza negar, em nenhuma categoria. Um agente era criado sob a regra e
  auditado sem ela — o mesmo padrão das versões 2.2.0 e 3.1.0. O critério agora vale nas duas, com a base
  declarada autoritativa pelo cliente tratada como decisão deliberada. Critérios novos, espelhando a criação:
  conjunto finito declarado como `enum` (o formulário de função aceita, confirmado); telefone do contato não
  coletado, porque a plataforma o entrega em `__CONTATO__`; variável de observações definida uma única vez; e cabeçalho `FUNÇÃO: nome` no topo da §2, que a criação
  deixou de escrever por ser pago em todo turno.
  Passo 0 corrigido: os comandos assumiam a pasta do cliente sem dizer, e o segundo sinal de categoria
  procurava `__X__` solto, que também casa em agente Integrado. Modelo alvo alinhado às skills de criação. O
  changelog saiu do `SKILL.md` para este arquivo.

- **3.1.0** — **Fila em branco na trilha resolvida deixou de ser reportada como defeito.** O critério "toda
  demanda tem destino" tratava "trilha sem fila" como violação sem exceção, contradizendo as skills de
  criação, em que a trilha de informação resolvida executa o transbordo com a fila em branco por desenho. A
  regra de decisão deliberada, só enunciada, não vencia o critério explícito: medido na suíte de evals, o
  auditor classificou essa fila como Crítica em 4 de 6 execuções, com base numa inferência sobre o schema da
  plataforma. Agora o critério traz a exceção, a regra de decisão deliberada diz onde procurar o registro de
  intenção, inferência sobre schema vai para "o que não foi possível julgar", e o plano ganha a seção
  obrigatória *Decisões deliberadas mantidas*.
- **3.0.0** — **Corrigido o contrato do runtime, e com ele sete critérios.** A §2 do manual é sempre-ativa —
  é o campo `Condições de Execução` da plataforma —, e não documentação como as skills afirmavam. Entram a
  tabela do contrato do runtime e a declaração do modelo alvo, que a auditoria não tinha: ela julgava sem
  saber para qual modelo o prompt fora escrito, a mesma lacuna que a 2.2.0 fechou para o formato XML.
  **Dois critérios foram invertidos:** pedir confirmação dos dados antes de executar era classificado como
  defeito e é o comportamento correto — o defeito real, preservado, é confirmar *depois* da execução ou
  pedir uma segunda confirmação; e "exemplo de diálogo é few-shot e vence a regra" saiu, porque exemplo de
  manual nunca chegou ao modelo e a seção de exemplos deixou de existir. **Um critério foi removido:** o
  mascaramento de documento, que o cliente descontinuou. Entram critérios para despedida escrita no prompt,
  blocos de perguntas relacionadas com meta de interações, mudança de demanda, modalidade de pagamento,
  coleta sem consumidor, e a conta de fusão de funções com os dois lados. A contagem de seções deixou de
  distinguir as categorias — as duas têm 2 — e virou achado de migração.
- **2.2.0** — Critério de formato de prompt: markdown estrutura, nunca XML. A regra e a medição (+217 tokens por turno por agente) já existiam nas skills de criação desde a adequação ao gpt-5.4-nano, mas não haviam chegado à auditoria — um agente podia ser criado sob a regra e auditado sem ela. Baseline com 3 repetições sobre um cliente-fixture cujo prompt inteiro era XML: **0 de 3** apontaram o formato, e **3 de 3** acharam o defeito-controle plantado na mesma seção, provando que auditaram e que a lacuna era de critério, não de atenção.
- **2.1.0** — Passo 0: determinar a categoria do agente antes de aplicar critério. Metade dos critérios só vale para agentes com base de conhecimento, e aplicá-los a um agente integrado produzia ruído de alta gravidade. Corrigido um **falso negativo silencioso**: a checagem de variável ausente do card ancorava o regex em `IA_`, e num agente integrado — onde as variáveis são nomes de parâmetro de endpoint — os dois lados voltavam vazios e a verificação passava sem ter verificado nada. Critério de sentinela alinhado à R21 do modelo estático.
- **2.0.0** — Autocontida e estruturada. Antes eram 934 palavras de prosa com **dois cabeçalhos** e 15 regras
  citadas por número de um documento externo. Numa medição com esse documento fora de alcance, a skill ainda
  achou 22 defeitos — porque trazia glosa inline —, mas em 5 regras a glosa era insuficiente e o auditor
  **observou sem julgar**: *"sei que exige mascaramento de CPF, não sei o formato"*. Agora cada verificação
  traz o critério de violação junto, as cinco dimensões viraram tabelas, e o Passo 3 acrescenta as
  verificações mecânicas que pegaram defeito real.
- **1.0.0** — Versão inicial.
