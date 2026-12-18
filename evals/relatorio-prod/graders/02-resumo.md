---
type: regex
weight: 1
pattern: '^##.*Resumo'
flags: m
target: { source: file, path: "ClinicaAurora/relatorios/Relatorio_Producao_ClinicaAurora.md" }
---
O resumo abre o documento, com qualquer numeração no título.
