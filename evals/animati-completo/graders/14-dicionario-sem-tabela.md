---
type: regex
weight: 1
pattern: '^\|\s*`?Variável`?\s*\|'
flags: m
match: not_contains
target: { source: file, path: "Clientes/ClinicaSerraAzul/config/variaveis.md" }
---
O dicionário não volta ao formato de tabela `Variável | Descrição | Regra de Validação | Funções`.
