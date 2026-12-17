---
type: llm
weight: 3
focus: { source: file, path: "Clientes/ClinicaValeVerde/config/agente.md" }
---
O arquivo é o prompt de um agente de WhatsApp que agenda exames e consultas. Julgue uma única coisa:

**Gravação sem resposta (erro ou timeout) nunca é refeita: o agente informa a instabilidade, sem confirmar nem negar, e transborda pedindo conferência. O resultado é decidido por `agendamento_resultado`, não por `valor`.**

PASSA se as duas partes estiverem escritas. REPROVA se a gravação entrar na regra geral de refazer a chamada.
