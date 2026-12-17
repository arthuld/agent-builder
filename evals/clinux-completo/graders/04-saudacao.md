---
type: regex
weight: 1
pattern: 'Posso agendar sua consulta ou seu exame por aqui'
match: contains
target: { source: file, path: "Clientes/ClinicaValeVerde/config/agente.md" }
---
Controle: a saudação literal está no prompt.
