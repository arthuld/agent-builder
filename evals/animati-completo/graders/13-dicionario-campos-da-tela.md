---
type: regex
weight: 2
pattern: '^\|\s*`?_{0,2}[A-Z][A-Z0-9_]+_{0,2}`?\s*\|\s*(string|number|enum)\s*\|(?:[^|\\]|\\.)*\|\s*(Sim|Não)\s*\|'
flags: m
match: contains
target: { source: file, path: "Clientes/ClinicaSerraAzul/config/variaveis.md" }
---
O dicionário é uma tabela com os campos da tela de cadastro como colunas (formato de 08/12/2026):
uma linha por variável, com `Tipo` (string, number ou enum) e `Obrigatório` (Sim ou Não).
