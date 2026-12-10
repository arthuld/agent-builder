# Changelog — agv-novo-animati

- **1.4.0** — **Proteção contra manipulação e aconselhamento fechado.** O esqueleto de Regras de Segurança ganha `### 🧱 Proteção contra Manipulação`, e os três blocos de segurança passam a ter formulação escrita na skill, com frases literais de recusa. Linha do pedido de formato técnico no Formato da Resposta. Motivo: medido em produção, um agente devolveu o retorno de uma função em JSON a pedido do usuário.
- **1.3.0** — **Cadastro separado da documentação.** O `config/variaveis.md` passa a ter três partes: `## Cadastro`, só com os campos da tela, na ordem `Nome`, `Tipo`, `Obrigatório`, `Valor (Regex \| Enum)`, `Descrição`, sem crase; `## Valores longos`, um bloco de código literal por variável para o regex e o enum com mais de 5 valores; e uma tabela interna com `Funções` e `Origem`. Motivo: na tabela única a prosa de `Regras` alargava a linha e escondia os campos que se copiam, e o regex copiado do texto cru levava a barra de escape para a tela. Os campos não mudam.
- **1.2.0** — **Dicionário em tabela com os campos da tela.** Cada seção do `config/variaveis.md` é uma tabela, uma linha por variável, com as colunas `Nome`, `Tipo`, `Valor (Regex \| Enum)`, `Obrigatório`, `Descrição`, `Funções` e `Origem`. Os campos não mudam. Motivo: o bloco por variável tinha os campos certos e lia mal; a tabela renderizada mostra uma variável por linha, com os campos lado a lado.
- **1.1.0** — Atualizada com os testes do primeiro cliente (Postman, 27/11/2026). **Nomes em três camadas:**
  globais e devolvidas mantêm o nome (a devolvida é a chave da resposta em maiúsculas); a coletada pelo agente
  vira `IA_ENTIDADE_CAMPO`, com as renomeações listadas e a URL trocada na plataforma. **Busca do agendamento**
  entra na sequência pós-gravação quando o anexo pede um identificador que a gravação não devolve (o
  accession). **Origem indicada e não testada** deixa de bloquear: entra `[A VALIDAR]` com trava (sem o valor,
  a função não é chamada e o status vai `FALHOU`); sem origem nenhuma, continua bloqueando. Também: `-1` com
  `mensagem_excecao` é falha técnica e nunca é mostrado; o item "Outras opções" das listas nunca é mostrado nem
  enviado; o retorno 3 da disponibilidade sobrescreve a unidade; preparo em PDF vai sozinho na mensagem
  seguinte; peso devolvido pela identificação não é perguntado; turno como parâmetro; motivo da falha em ENUM.
  **Dicionário com os campos da tela.** O `config/variaveis.md` deixa de ser tabela de quatro colunas: cada
  variável é um bloco com `Nome`, `Tipo`, `Valor (Regex | Enum)`, `Obrigatório` e `Descrição`, na ordem da tela
  de cadastro, seguidos de linhas internas. `Tipo` só aceita `string`, `number` e `enum`. Motivo: quem cadastra
  copiava a coluna de validação, em prosa, para cinco campos do formulário. Endpoints guardam a URL da relação ao lado da URL a cadastrar.
- **1.0.0** — Versão inicial. Terceira categoria de agente: autoagendamento integrado ao Animati (netpacs).
  Gera a partir da relação de endpoints, sem cliente de referência. Duas diferenças deliberadas em relação à
  Clinux: o agente anexa o pedido e envia o preparo sozinho, numa sequência fixa depois da gravação, travada
  por dois parâmetros ENUM obrigatórios no transbordo de concluído; e o preparo é só o que a função devolve.
  O mapa de origem do Passo 0 bloqueia a escrita quando um parâmetro de etapa obrigatória não tem de onde vir
  — o caso que motivou a regra foi o accession do anexo, que a gravação não devolvia.
