---
type: regex
weight: 2
pattern: '«|\{|\[PERGUNTAR\]'
match: not_contains
target: { source: file, path: "Clientes/ClinicaValeVerde/config/agente.md" }
---
Nenhum marcador nem espaço do modelo sobra no prompt.
