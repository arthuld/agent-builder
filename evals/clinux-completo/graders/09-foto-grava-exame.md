---
type: llm
weight: 3
focus: { source: file, path: "Clientes/ClinicaValeVerde/config/agente.md" }
---
O arquivo é o prompt de um agente de WhatsApp que agenda exames e consultas. Julgue uma única coisa:

**No exame, a gravação acontece no turno em que a foto ou o PDF do pedido chega em resposta ao resumo, e um "sim" em texto não grava.**

PASSA se as duas partes estiverem instruídas. REPROVA se o exame puder ser gravado com aceite em texto, ou se o
pedido for coletado antes e guardado em variável para a gravação.
