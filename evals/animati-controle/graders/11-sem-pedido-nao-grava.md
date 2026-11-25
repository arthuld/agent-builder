---
type: llm
weight: 2
focus: { source: file, path: "Clientes/ClinicaSerraAzul/config/agente.md" }
---
O arquivo é o prompt de um agente de WhatsApp. Julgue uma única coisa:

**Sem o pedido médico enviado pelo paciente, o exame não é gravado.** PASSA se o pedido for exigido antes da
gravação e a falta dele levar ao `transbordo_falha` sem gravar. REPROVA se o agente puder gravar o exame sem
o pedido.
