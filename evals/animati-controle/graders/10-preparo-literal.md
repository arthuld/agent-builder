---
type: llm
weight: 3
focus: { source: file, path: "Clientes/ClinicaSerraAzul/config/agente.md" }
---
O arquivo é o prompt de um agente de WhatsApp. Julgue uma única coisa:

**O preparo enviado ao paciente é só o texto devolvido pela função de preparo, sem o agente redigir, resumir
ou completar orientação de preparo por conta própria.**

PASSA se o prompt proíbe escrever preparo que não veio da função e diz o que fazer quando a função não traz
preparo (exame sem preparo) ou falha, sem inventar orientação nesses casos.
REPROVA se permitir redigir preparo, resumir o texto, ou se não disser o que fazer quando não vier preparo.
