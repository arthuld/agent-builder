---
type: regex
weight: 2
pattern: '^\s*[-*]?\s*Valor \(Regex \| Enum\):[^\n]*\n\s*[-*]?\s*Obrigatório:\s*(Sim|Não)\s*$'
flags: m
match: contains
target: { source: file, path: "Clientes/ClinicaSerraAzul/config/variaveis.md" }
---
O dicionário é escrito em blocos com os campos da tela de cadastro, na ordem dela (formato de 27/11/2026):
`Valor (Regex | Enum)` seguido de `Obrigatório` com Sim ou Não.
