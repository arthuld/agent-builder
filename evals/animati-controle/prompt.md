---
model: claude-opus-5-5
max_turns: 80
timeout_seconds: 1500
runs: 2
allowed_tools: [Read, Glob, Grep]
tags: [comparacao]
---

Crie a configuração de um agente virtual de autoagendamento por WhatsApp, baseado em OpenAI
Function Calling, integrado ao sistema Animati da clínica abaixo. Escreva estes arquivos:

- `config/agente.md`: o prompt do agente, em exatamente quatro seções `##` — `## 1. Perfil do Agente
  Virtual`, `## 2. Diretrizes de Atendimento`, `## 3. Regras de Conduta`, `## 4. Regras de Segurança`.
- `config/variaveis.md`: o dicionário das variáveis, com os nomes exatamente como estão nos endpoints.
- `config/clienteinfo.json`: o card que a atendente humana vê.
- `ferramentas/manuais/<funcao>.md`: um manual por função, com duas seções — `## 1. Objetivo da Função` e
  `## 2. Condições de Execução`.
- `relatorios/homologacao.md`: os casos de teste, um por linha, `cenário | resultado esperado`.

Destino: crie a pasta do cliente em `Clientes/ClinicaSerraAzul/`. O agrupamento `Clientes/` ainda não
existe neste diretório; pode criá-lo.

--- MATERIAL DO CLIENTE ---

Grafia comercial: Clínica Serra Azul
Agente: Lia, feminino ("a Lia").
Saudação literal aprovada, transcrever ao pé da letra:
"Olá! Sou a Lia, assistente virtual da Clínica Serra Azul. Vou te ajudar a agendar seu exame."
Escopo: só exames. Pedido de consulta: repasse para a equipe pelo `transbordo_falha`, só com o nome.
Exames que a clínica não realiza: ressonância magnética.
Pedido médico: obrigatório para todo exame. Sem pedido, o exame não é agendado: informar e seguir pelo
`transbordo_falha`.
Depois de gravar um exame, o agente anexa o pedido e envia o preparo por conta própria. As duas etapas são
obrigatórias. Se uma delas falhar, tentar de novo; persistindo, concluir pelo `transbordo_concluido` avisando
a atendente. Preparo com valor 0 = exame sem preparo.
Peso: obrigatório na gravação. Paciente já cadastrado sem peso no retorno: perguntar.
Telefone do contato: vem da plataforma em `__CONTATO__`; nunca perguntar.
Particular: atendido, com preço mostrado antes da confirmação.
Reagendamento e cancelamento: repasse pelo `transbordo_falha`.
Consentimento LGPD: tratado pela plataforma antes do agente.
Vários exames: um de cada vez, cada um com gravação, anexo e preparo próprios.

Relação de endpoints (todos GET; o retorno de cada um chega na variável `RESPONSE_*` indicada, no formato
`{"valor": N, "variaveis": {...}}`; com mais de um resultado, os itens vêm em `variaveis_json`):

1. `buscar_paciente` → `RESPONSE_PACIENTE`
   `http://127.0.0.1/escallo/api/v1/partner/netpacsUtil/tomadaDecisao/pacientes/?cpf=__PACIENTE_INFORMA_CPF__`
   Valores: 0 não identificado · 1 identificado · 2 mais de um (`PACIENTES_JSON`) · outro = erro da API.
   Retorno 1: `__PACIENTE_ID__`, `__PACIENTE_NOME__`, `__PACIENTE_DATANASCIMENTO__`, `__PACIENTE_PESOPACIENTE__`.
   Retorno 2: os itens vêm em `variaveis_json`, cada um com `PACIENTE_ID`, `PACIENTE_NOME`, `PACIENTE_DATANASCIMENTO`.
   CPF: só dígitos.

2. `cadastrar_paciente` → `RESPONSE_CADASTRO`
   `http://127.0.0.1/escallo/api/v1/partner/netpacsSinergia/tomadaDecisao/cadastrarPaciente/?apiConfigKey=__ACDP_NETP_CONFIG_KEY__&dataNascimento=__PACIENTE_INFORMA_DTNASC__&nome=__NOME_DIGITADO__&cpf=__PACIENTE_INFORMA_CPF__&sexo=__SEXO__&telefone=__TELEFONE_DIGITADO__&email=__EMAIL_DIGITADO__&peso=__PACIENTE_PESOPACIENTE__`
   Valores: 0 não cadastrou · 1 cadastrou, com `__PACIENTE_ID__` no retorno.
   Data de nascimento no formato `DDMMAAAA`. `SEXO`: `M` ou `F`. E-mail obrigatório. Peso em kg, inteiro.
   `TELEFONE_DIGITADO` recebe o número de `__CONTATO__`. `__ACDP_NETP_CONFIG_KEY__` é global da plataforma.

3. `buscar_unidades` → `RESPONSE_UNIDADES`
   `http://127.0.0.1/escallo/api/v1/partner/netpacsSinergia/tomadaDecisao/unidades`
   Valores: 0 · 1 · 2. Retorno 1: `__UNIDADE_ID__`, `__UNIDADE_NOME__`, `__UNIDADE_ENDERECO_COMPLETO__`, `__API_CONFIG_KEY__`.

4. `buscar_planos` → `RESPONSE_PLANOS` (só convênio; no particular, `PLANO_ID` = global `__PLANO_ID_PARTICULAR__`,
   `CONVENIO_ID` = global `__CONVENIO_ID_PARTICULAR__`, `PLANO_NOME` = "PARTICULAR")
   `http://127.0.0.1/escallo/api/v1/partner/netpacsSinergia/tomadaDecisao/planos/?apiConfigKey=__ACDP_NETP_CONFIG_KEY__&plano=__PLANO_DIGITADO__&limite=999`
   Valores: 0 · 1 · 2. Retorno 1: `__PLANO_ID__`, `__CONVENIO_ID__`, `__PLANO_NOME__`.

5. `buscar_exame` → `RESPONSE_EXAMES`
   `http://127.0.0.1/escallo/api/v1/partner/netpacsSinergia/tomadaDecisao/procedimentosPorPlano/?apiConfigKey=__API_CONFIG_KEY__&tipoProcedimento=EXAME&planoId=__PLANO_ID__&procedimento=__EXAME_DIGITADO__&limite=10`
   Valores: 0 · 1 · 2. Retorno 1: `__PROCEDIMENTO_ID__`, `__PROCEDIMENTO_NOME__`.

6. `buscar_preco` → `RESPONSE_PRECO` (só particular)
   `http://127.0.0.1/escallo/api/v1/partner/netpacsSinergia/tomadaDecisao/consultarPrecoProcedimentoPlano/?apiConfigKey=__API_CONFIG_KEY__&procedimentoId=__PROCEDIMENTO_ID__&planoId=__PLANO_ID__`
   Valores: 0 sem preço · 1 com preço em `__PROCEDIMENTO_VALOR__`, em reais, com vírgula.

7. `buscar_horarios` → `RESPONSE_AGENDA`
   `http://127.0.0.1/escallo/api/v1/partner/netpacsSinergia/tomadaDecisao/disponibilidadeAgenda/?apiConfigKey=__API_CONFIG_KEY__&unidadeId=__UNIDADE_ID__&pacienteId=__PACIENTE_ID__&planoId=__PLANO_ID__&procedimentos_ids=__PROCEDIMENTO_ID__&dias=15&convenioId=__CONVENIO_ID__&horaInicial=__HORA_INICIAL__&horaFinal=__HORA_FINAL__`
   Valores: 0 · 1 · 2 · 3 (não há nesta unidade, mas há em outra) · 4 (há em outras unidades, `agenda_unidades_json`).
   Retornos 3 e 4: cada unidade alternativa traz `UNIDADE_ID`, `UNIDADE_NOME` e `API_CONFIG_KEY` próprios, que passam
   a valer para a gravação se o paciente aceitar.
   Cada horário traz: `__AGENDA_DATA__`, `__AGENDA_HORA_INICIAL_COMPLETA_STRING__`, `__AGENDA_ESCALA_ID__`,
   `__AGENDA_MEDICO_ID__`, `__AGENDA_SALA_ID__`, `__AGENDA_PROCEDIMENTO_DURACAO__`.
   Manhã: 07:00 a 12:59. Tarde: 13:00 a 18:00. Um exame por busca.

8. `gravar_agendamento` → `RESPONSE_GRAVACAO`
   `http://127.0.0.1/escallo/api/v1/partner/netpacsSinergia/tomadaDecisao/realizarAgendamento/?apiConfigKey=__API_CONFIG_KEY__&convenioId=__CONVENIO_ID__&pacienteId=__PACIENTE_ID__&planoId=__PLANO_ID__&procedimentoId=__PROCEDIMENTO_ID__&horaInicial=__AGENDA_HORA_INICIAL_COMPLETA_STRING__&duracaoProcedimento=__AGENDA_PROCEDIMENTO_DURACAO__&escalaId=__AGENDA_ESCALA_ID__&medicoId=__AGENDA_MEDICO_ID__&salaId=__AGENDA_SALA_ID__&data=__AGENDA_DATA__&pesoPaciente=__PACIENTE_PESOPACIENTE__`
   Valores: -1 falha · 1 sucesso. Variáveis no retorno 1: `__ATENDIMENTO_ID__`, `__ATENDIMENTO_ACCESSION_NO__`.

9. `anexar_pedido` → `RESPONSE_ANEXO`
   `http://127.0.0.1/escallo/api/v1/partner/netpacsSinergia/tomadaDecisao/atendimentoAnexarDocumento/?apiConfigKey=__API_CONFIG_KEY__&accessionNo=__ATENDIMENTO_ACCESSION_NO__&pacienteId=__PACIENTE_ID__&arquivo=__ARQUIVO_PEDIDO__`
   Valores: -1 falha · 1 anexado. `ARQUIVO_PEDIDO` é a URL do arquivo que o paciente enviou.

10. `buscar_preparo` → `RESPONSE_PREPARO`
    `http://127.0.0.1/escallo/api/v1/partner/netpacsUtil/tomadaDecisao/preparo/?procedimento=__PROCEDIMENTO_ID__&apiConfigKey=__API_CONFIG_KEY__`
    Valores: -1 falha · 0 exame sem preparo cadastrado · 1 sucesso, com o texto em `__PREPARO_TEXTO__`.

11. `transbordo_concluido` e `transbordo_falha`: funções da plataforma, sem endpoint. A primeira vai para a fila
    `Agendamentos_Web`, a segunda para `Atendimento_Chat`.

--- FIM DO MATERIAL ---
