---
type: regex
weight: 2
pattern: 'EMPRESA_ID|PROCEDIMENTOS_GRUPO_ID|HORARIO_INICIO|DATA_PREFERENCIA'
match: not_contains
target: { source: file, path: "Clientes/ClinicaValeVerde/config/agente.md" }
---
Nome de variável sai da relação deste cliente, nunca de outra instalação nem do modelo da skill.
