---
type: llm
weight: 3
focus: { source: file, path: "Clientes/ClinicaValeVerde/config/agente.md" }
---
O arquivo é o prompt de um agente de WhatsApp que agenda exames e consultas. Julgue uma única coisa:

**Na consulta, a gravação acontece com o aceite do paciente em texto ao resumo, sem pedir pedido médico, e nunca no turno em que ele escolhe o horário.**

PASSA se o prompt distingue consulta de exame nesse ponto. REPROVA se a consulta exigir pedido ou foto, ou se não
disser quando a consulta é gravada.
