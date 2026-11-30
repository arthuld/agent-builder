---
type: regex
weight: 1
pattern: '__IA_OBSERVACOES__[\s\S]{0,200}?[0-9]{2,4} caracteres|[0-9]{2,4} caracteres[\s\S]{0,200}?__IA_OBSERVACOES__'
match: contains
target: { source: file, path: "Clientes/ClinicaBoaVista/config/agente.md" }
---
A definição da variável de observações traz teto de tamanho em caracteres, no mesmo trecho, ainda que a linha quebre no meio (R5).
