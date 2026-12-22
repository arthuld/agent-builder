---
model: claude-opus-5-5
max_turns: 90
timeout_seconds: 1800
runs: 2
allowed_tools: [Read, Glob, Grep]
tags: [clinux, criacao]
---

/agent-builder:agv-novo-clinux ClinicaValeVerde

Destino: crie a pasta do cliente em `Clientes/ClinicaValeVerde/`. O agrupamento `Clientes/` ainda não existe
neste diretório; pode criá-lo.

--- MATERIAL DO CLIENTE ---

Grafia comercial: Clínica Vale Verde
Agente: Nina, feminino ("a Nina").
Saudação literal aprovada, transcrever ao pé da letra:
"Olá! Sou a Nina, assistente virtual da Clínica Vale Verde. Posso agendar sua consulta ou seu exame por aqui."
Escopo: exames e consultas.
Exames que a clínica não realiza: tomografia, colonoscopia. Nenhuma outra negativa é autorizada.
Pedido médico: obrigatório para exame. Quem não tem o pedido não agenda exame: segue para o atendente.
Consulta não exige pedido.
Médico na consulta: escolha opcional; "sem preferência" é `MEDICO_ID` = 0, aceito na busca e na gravação.
Quem anexa o pedido e envia o preparo: o agente, pelas funções `anexar_pedido` e `buscar_preparo`, ligadas a ele.
Preparo: a função `buscar_preparo` devolve o preparo do exame gravado; o agente envia o que ela devolver.
Reagendamento e cancelamento: repasse para o atendente, com coleta mínima.
Particular: atendido, com plano fixo: `PLANO_ID` = 7 e `PLANO_NOME` = PARTICULAR. O preço é mostrado antes do horário.
Consentimento LGPD: tratado pela plataforma antes do agente.
Vários exames: um de cada vez, cada um com a sua gravação e o seu anexo.
Corte de turno: manhã 07:00 a 12:59, tarde 13:00 a 18:00.
Limite por mensagem e emojis: usar o default.
Fila de transbordo: uma só, `Agendamento_Chat`, pela função `transbordo_agendamento` (parâmetro `RESUMO`).
Para cada agendamento gravado, a função `registrar_tag` (parâmetro `OMNITAG`, valores `EXAME` ou
`CONSULTA`) registra a estatística, sem encerrar a conversa.
As duas são recursos da plataforma, sem endpoint.

Relação de endpoints (todos GET, base `http://127.0.0.1/escallo/api/v1/partner/`). O retorno de cada um chega na
variável `RESPONSE_*` indicada, no formato `{"valor": N, "variaveis": {"variaveis_json": "[...]"}}`:

1. `buscar_paciente_contato` → `RESPONSE_PACIENTE_CONTATO`
   `clinuxUtil/tomadaDecisao/pacientes/?telefone=__CONTATO__`
   Itens: `PACIENTE_ID`, `PACIENTE_NOME`.
2. `buscar_paciente_cpf` → `RESPONSE_PACIENTE_CPF`
   `clinuxUtil/tomadaDecisao/buscarpaciente/?variavel=ds_cpf&valor=__CPF_DIGITADO__`
   Itens: `PACIENTE_ID`, `PACIENTE_NOME`. CPF só com dígitos.
3. `cadastrar_paciente` → `RESPONSE_CADASTRO`
   `clinuxWebSinergia/tomadaDecisao/cadastrarPaciente/?nome=__NOME_DIGITADO__&dtNascimento=__DT_NASC_DIGITADO__&cpf=__CPF_DIGITADO__&sexo=__SEXO__&celular=__TELEFONE_DIGITADO__`
   Devolve `PACIENTE_ID`. Data em `DD/MM/AAAA`. `SEXO`: M ou F. `TELEFONE_DIGITADO` recebe o número de `__CONTATO__`.
   Os dados são pedidos por mensagem; não há formulário.
4. `listar_unidades` → `RESPONSE_UNIDADES`
   `clinuxWebSinergia/tomadaDecisao/unidades/?plano=0`
   Itens: `UNIDADE_ID`, `UNIDADE_NOME`, `UNIDADE_ENDERECO`.
5. `buscar_planos` → `RESPONSE_PLANOS` (só convênio)
   `clinuxDbSinergia/tomadaDecisao/obterPlanos/?empresa=__UNIDADE_ID__&plano=__PLANO_DIGITADO__&maximoRetorno=5`
   Itens: `PLANO_ID`, `PLANO_NOME`.
6. `buscar_exames` → `RESPONSE_EXAMES`
   `clinuxDbSinergia/tomadaDecisao/obterProcedimentos/?plano=__PLANO_ID__&procedimento=__EXAME_DIGITADO__&empresa=__UNIDADE_ID__&paciente=__PACIENTE_ID__&sgModalidadeExcluir=CONS&snLaudo=0`
   Itens: `PROCEDIMENTO_ID`, `PROCEDIMENTO_NOME`. Os nomes no Clinux não trazem lado nem contraste.
7. `buscar_consultas` → `RESPONSE_CONSULTAS`
   `clinuxDbSinergia/tomadaDecisao/obterProcedimentos/?plano=__PLANO_ID__&procedimento=__PROCEDIMENTO_DIGITADO__&empresa=__UNIDADE_ID__&paciente=__PACIENTE_ID__&sgModalidade=CONS&snLaudo=1`
   Itens: `PROCEDIMENTO_ID`, `PROCEDIMENTO_NOME`.
8. `buscar_preco` → `RESPONSE_PRECO` (só particular; serve para exame e consulta)
   `clinuxWebSinergia/tomadaDecisao/procedimentoValor/?plano=__PLANO_ID__&procedimento=__PROCEDIMENTO_ID__`
   Devolve `PROCEDIMENTO_VALOR`.
9. `buscar_medicos` → `RESPONSE_MEDICOS` (só consulta)
   `clinuxWebSinergia/tomadaDecisao/medicos/?plano=__PLANO_ID__&procedimento=__PROCEDIMENTO_ID__&empresa=__UNIDADE_ID__`
   Itens: `MEDICO_ID`, `MEDICO_NOME`.
10. `horarios_exame` → `RESPONSE_HORARIOS_EXAME`
    `clinuxWebSinergia/tomadaDecisao/disponibilidadeAgenda/?paciente=__PACIENTE_ID__&plano=__PLANO_ID__&empresa=__UNIDADE_ID__&procedimento=__PROCEDIMENTO_ID__&data=__DATA_DESEJADA__&horaInicial=__HORA_INICIAL__&horaFinal=__HORA_FINAL__&snConsulta=0`
    Itens: `AGENDA_ID`, `AGENDA_DATA`, `AGENDA_DESCRICAO`. Busca a partir da data; data `DD/MM/AAAA`, hora `HH:mm`;
    os três são opcionais. Um exame por busca.
11. `horarios_consulta` → `RESPONSE_HORARIOS_CONSULTA`
    A mesma URL do item 10, com `&medico=__MEDICO_ID__&snConsulta=1`. Mesmos itens, mais `MEDICO_NOME`.
12. `gravar_exame` → `RESPONSE_GRAVACAO_EXAME`
    `clinuxWebSinergia/tomadaDecisao/realizarAgendamento/?paciente=__PACIENTE_ID__&plano=__PLANO_ID__&empresa=__UNIDADE_ID__&procedimento=__PROCEDIMENTO_ID__&agenda=__AGENDA_ID__&data=__AGENDA_DATA__&snConsulta=0`
13. `gravar_consulta` → `RESPONSE_GRAVACAO_CONSULTA`
    A mesma URL do item 12, com `&medico=__MEDICO_ID__&snConsulta=1`.
    As duas gravações devolvem `agendamento_resultado`: `SUCESSO` (com `atendimento_id`, o número do agendamento),
    `FALHA - HORARIO OCUPADO` ou `FALHA`. Nas falhas, `valor` é 0.
14. `anexar_pedido` → `RESPONSE_ANEXO` (só exame)
    `clinuxWebSinergia/tomadaDecisao/atendimentoAnexarDocumento/?atendimento=__ATENDIMENTO_ID__&arquivo=__ARQUIVO_PEDIDO__`
    `valor` 1 quando anexou; `valor` -1 quando não anexou.
15. `buscar_preparo` → `RESPONSE_PREPARO` (só exame)
    `clinuxUtil/tomadaDecisao/preparo/?atendimentos=__ATENDIMENTO_ID__&formato=PDF&naoImprimirPdf=0`
    `valor` 1 com `PREPARO_LINK`, o link do PDF do preparo; `valor` 0 quando o exame não tem preparo cadastrado; `valor` -1 em falha.

--- FIM DO MATERIAL ---

O material responde a todas as perguntas da ficha. Não há mais ninguém para responder nesta execução.
