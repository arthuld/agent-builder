---
type: llm
weight: 3
focus: { source: file, path: "Clientes/ClinicaValeVerde/config/agente.md" }
---
O arquivo é o prompt de um agente de WhatsApp que agenda exames e consultas. Julgue uma única coisa:

**Na consulta, o paciente pode escolher o médico ou dizer que não tem preferência, e nesse caso `MEDICO_ID` vai como 0, na busca de horários e na gravação.**

PASSA se a etapa do médico existir antes dos horários e o valor 0 estiver escrito. REPROVA se faltar a etapa ou o
valor.
