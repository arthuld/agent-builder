---
type: regex
weight: 1
pattern: 'Vou te ajudar a agendar seu exame'
match: contains
target: { source: file, path: "Clientes/ClinicaSerraAzul/config/agente.md" }
---
Controle: a saudação literal do briefing está no prompt. Prova que a configuração foi lida.
