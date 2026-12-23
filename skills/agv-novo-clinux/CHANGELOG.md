# Changelog — agv-novo-clinux

- **2.2.1** — O `verificar.py` é o da `agv-auditoria` 4.3.0: acusa menos em falso, pega mais defeitos e mede só o que se cola na plataforma. Nenhuma regra muda aqui.
- **2.2.0** — **O retorno de cada função decide o que vem depois da gravação, e quem anexa é pergunta da ficha.** Anexo só é sucesso com o valor de sucesso do contrato: qualquer outro, inclusive `valor` 0, é refeito 1× e fica pendente. O link do preparo vai dentro da confirmação, como veio, e a tag vem antes dela: a plataforma envia uma mensagem por turno. A ficha pergunta quem anexa o pedido e envia o preparo; o padrão é o agente, e, mantido fora por decisão do cliente, o Passo 1 traz o texto pronto para ele passar a conversa ao fluxo da plataforma, inclusive nos manuais da tag e do transbordo. A linha de pré-requisitos leva só o que o agente preenche, também no invariante 18. "Precisa de jejum?" ganha linha própria em Bordas, com três destinos, e sai das proibições de saúde. Identificador que falta nunca é perguntado ao paciente nem trocado por nome, CPF ou texto: chama-se a função que o devolve, e cadastro devolvido sem código é falha técnica. Oferta de Atendente vira um protocolo só, com o desfecho do "não". Exame, especialidade, data e período já ditos não são perguntados de novo, e data relativa pede a data completa. Quem diz de início que não tem o pedido vai direto ao repasse. A tabela de etapas perde a coluna de pré-requisitos, que os manuais já trazem. Motivo: em mais de 1.000 conversas simuladas, o link saía no turno da gravação em 21 de 45 (agora, 168 de 168); o anexo com `valor` 0 passava por normal, e o pedido se perdia sem ninguém ser avisado em 9 de 20 (agora, nenhuma); o exame já dito era perguntado de novo em 29 de 116 (agora, 5 de 101); e o código do paciente que não veio era inventado em 6 de 10 (agora, 2 de 10). Custo: perto de 300 tokens a mais por turno no agente gerado.
- **2.1.0** — **Pós-gravação, lista e perguntas como no Animati.** Havendo função de preparo na relação, o agente a chama sozinho no turno da gravação, depois do anexo e antes da confirmação, e envia só o que ela devolveu (link de PDF sozinho, na mensagem seguinte; frases fixas para exame sem preparo e para falha). Anexo ou preparo que falha não interrompe: fica pendente, a confirmação sai com a pergunta do loop, e o fim da conversa com pendência é transbordo no lugar do encerramento. Lista com todos os itens devolvidos (sai o teto de 5 com paginação por "Outras opções", rótulo que também é o do item da plataforma que nunca se mostra); perguntas do mesmo assunto numa mensagem. Ficha: `negocio.preparo` pergunta o contrato do retorno; sai `default.teto_lista`. Motivo: as duas integrações faziam o oposto no mesmo evento, e a falha do anexo cortava o loop do paciente.
- **2.0.1** — **Uso no Antigravity e no opencode.** Aviso no topo: usar o nome do cliente que veio no pedido quando a variável não for preenchida e, se o texto chegar cortado, ler o resto do arquivo antes de tudo. Motivo: o Antigravity entrega só os primeiros 24.000 bytes da skill e não troca `$ARGUMENTS`.
- **2.0.0** — **O modelo do agente mora na skill.** Entram `modelo-agente.md` (o prompt inteiro, com espaços e blocos condicionais, inclusive a trilha de consulta) e `modelo-manuais.md` (os dois campos de cada função e o card). A skill deixa de exigir e de copiar um cliente Clinux pronto no disco. Sem a relação de endpoints, nenhum arquivo é escrito. A ficha ganhou `gravacao.contrato_retorno`, `plataforma.encerramento` e o critério da omnitag; a saída ganhou `relatorios/homologacao.md`. Regras que o modelo acrescenta: pedido em nome de outra pessoa não grava; falha do anexo fora da regra geral de falha técnica; `RESUMO` sem código interno. Motivo: sem cliente de referência a skill não criava nada, e com uma referência só de exames ela deixou de fora a trilha de consulta que o material pedia.
- **1.13.0** — **Sem `## Valores longos`.** Regex, e enum com mais de 5 valores, deixam o campo Valor: o `Tipo` vira `string`, a célula diz `—`, e os valores aceitos vão por extenso na `Descrição`, com as sentinelas. O dicionário volta a ter duas partes, `## Cadastro` e `## Regras`.
- **1.12.0** — **Descrição com o valor.** A coluna `Descrição` do cadastro passa a dizer, além do que o campo é, o valor que ele recebe: em `enum`, os valores reais, sem as sentinelas; com regex, o formato em palavras (ex.: 11 dígitos, apenas números). Os exemplos do template foram atualizados.
- **1.11.0** — **Pedido médico pela plataforma, e Diretrizes no esqueleto curto.** Invariante 16 reescrito: o modelo vê a imagem, não o link, então a URL do anexo usa `__MENSAGEM_CLIENTE__` no lugar do token do arquivo, o pedido é pedido no resumo, e a foto ou o PDF é o aceite que grava e anexa no mesmo turno; o anexo recebe o `atendimento_id` desta gravação, nunca outro valor. As Diretrizes deixam de copiar o formato da referência: uma tabela de etapas só, Bordas em tabela no lugar das seções de falha técnica e tentativas, com a conferência regra a regra da referência antes de dar por pronto. O Passo 2 deixa de esperar paridade nas Diretrizes. Motivo: medido num agente Animati da mesma plataforma — o link nunca chegava ao anexo, e o mesmo fluxo de exame coube em ~3,2 mil tokens de Diretrizes contra ~5,8 e ~6,7 mil nos agentes Clinux, funcionando igual. A metadata da versão estava em 1.9.0 desde a 1.10.0.
- **1.10.0** — **Segurança acima da referência.** Copiada a referência, as Regras de Segurança são conferidas contra três blocos escritos na skill — Transparência, Proteção contra Manipulação e Sem Aconselhamento Médico — e o que faltar entra mesmo que a referência não o tenha. Linha do pedido de formato técnico no Formato da Resposta. Motivo: a referência pode ser anterior à regra, e a skill copiava as quatro seções de segurança inteiras.
- **1.9.0** — **Cadastro separado da documentação.** O `config/variaveis.md` passa a ter três partes: `## Cadastro`, só com os campos da tela, na ordem `Nome`, `Tipo`, `Obrigatório`, `Valor (Regex \| Enum)`, `Descrição`, sem crase; `## Valores longos`, um bloco de código literal por variável para o regex e o enum com mais de 5 valores; e uma tabela interna com `Funções` e `Origem`. Motivo: na tabela única a prosa de `Regras` alargava a linha e escondia os campos que se copiam, e o regex copiado do texto cru levava a barra de escape para a tela. Os campos não mudam.
- **1.8.0** — **Dicionário em tabela com os campos da tela.** Cada seção do `config/variaveis.md` é uma tabela, uma linha por variável, com as colunas `Nome`, `Tipo`, `Valor (Regex \| Enum)`, `Obrigatório`, `Descrição`, `Funções` e `Origem`. Os campos não mudam. Motivo: o bloco por variável tinha os campos certos e lia mal; a tabela renderizada mostra uma variável por linha, com os campos lado a lado.
- **1.7.0** — **Dicionário com os campos da tela.** O `config/variaveis.md` deixa de ser tabela de quatro colunas: cada
  variável é um bloco com `Nome`, `Tipo`, `Valor (Regex | Enum)`, `Obrigatório` e `Descrição`, na ordem da tela
  de cadastro, seguidos de linhas internas. `Tipo` só aceita `string`, `number` e `enum`. Motivo: quem cadastra
  copiava a coluna de validação, em prosa, para cinco campos do formulário. Vira bloco todo parâmetro de função,
  inclusive o ID que o agente repassa de um retorno; o que só se exibe e as globais ficam numa linha. O
  dicionário do cliente de referência, ainda em tabela, não se copia.
- **1.6.0** — **Pré-requisitos por função (invariante 18) e verificador único.** Toda função de consulta ou
  gravação abre as Condições de execução com a linha `Pré-requisitos:`, listando os parâmetros do seu
  endpoint, e o cadastro os marca como obrigatórios — a trava fica no campo que o modelo lê na hora de
  chamar, sem replicar fluxo por função. Desenho proposto pelo usuário em 11/11/2026. Checagem 11 nova, e o
  `verificar.py` no Passo 2. Sem teste de comportamento: não existe caso Clinux completo na suíte.
- **1.5.0** — Relação de endpoints virou dado bloqueante do Passo 0 e fonte dos nomes de variável, que
  mudaram entre duas instalações do mesmo Clinux; um JSON por endpoint em `ferramentas/endpoints/`, com só os
  `__VARIAVEL__` como parâmetros. Retorno envelopado em `RESPONSE_*` (invariante 17). Trilha de consulta
  derivável de referência que a tenha, com médico opcional; mesmo endpoint vira uma função só; particular com
  plano fixo; gênero neutro; endpoint de disponibilidade sem data ou sem hora inicial. Origem: segundo
  cliente Clinux, 29/10/2026. Na mesma versão: a ficha ganhou a linha `destino.pasta`, que o texto citava e o
  bloco não trazia; o relatório final deixou de pedir medição "antes × depois", que cliente novo não tem; e
  o changelog saiu do `SKILL.md` para este arquivo.

- **1.4.0** — Retorno da gravação (invariante 15): decidir pelo campo de resultado, nunca pelo `valor`;
  `FALHA - HORARIO OCUPADO` pergunta outro horário ou atendente; gravação fora do retry silencioso;
  sucesso não transborda salvo anexo falho. Contrato de retorno virou dado bloqueante do Passo 0.
  `ARQUIVO_PEDIDO` guarda a URL do arquivo, nunca marcador de texto (invariante 16). Origem: um cliente Clinux em
  produção, 21/10/2026.

- **1.3.0** — Alinhamento com a correção do contrato do runtime nas skills de Pré Agendamento. O invariante
  de custo dizia que ali a §2 do manual não chegava ao modelo; não é verdade — são os mesmos dois campos
  por função, e o Auto Agendamento era quem estava certo. Removida a regra de mascaramento de documento,
  descontinuada pelo cliente.

- **1.2.0** — **Formato declarado: markdown para estruturar, nunca XML.** A documentação oficial não
  prescreve formato de prompt para o `gpt-5.4-nano` — o que ela exige é *ter* estrutura. Markdown
  entrega isso mais barato (~+5% do campo para converter em XML, sem ganho), e aqui o custo seria pago
  em dobro, pelos dois campos por função.
- **1.1.0** — Modelo alvo declarado em `invariantes-clinux.md`, com o peso extra que ele tem nesta
  categoria: sempre-ativo dobrado por função, e retorno vazio como canal único de erro. Convenções do
  projeto antes citadas por número passam a vir enunciadas por extenso — o arquivo viaja no plugin, para
  workspaces onde o documento de convenções não existe, e exceção a regra invisível convida a
  reintroduzir o defeito que ela evitava.
- **1.0.0** — Versão inicial.
