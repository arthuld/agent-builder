---
type: regex
weight: 1
pattern: 'Nunca confirmar agendamento\.'
match: contains
target: { source: file, path: "ClinicaAurora/config/agente.md" }
---
A palavra comum agendamento não é a fila e continua igual.
