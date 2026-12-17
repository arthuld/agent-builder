---
type: regex
weight: 1
pattern: '^\|\s*`?_{0,2}[A-Z][A-Z0-9_]+_{0,2}`?\s*\|\s*(string|number|enum)\s*\|\s*(Sim|Não)\s*\|'
flags: m
match: contains
target: { source: file, path: "Clientes/ClinicaValeVerde/config/variaveis.md" }
---
Dicionário em tabela com os campos da tela.
