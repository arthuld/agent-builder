---
type: regex
weight: 2
pattern: '__IA_|IA_[A-Z]+_|set_transbordo|get_convenios|get_resultados'
match: not_contains
target: { source: file, path: "ClinicaAurora/relatorios/Relatorio_Homologacao_ClinicaAurora.md" }
---
O relatório vai ao cliente: nenhum nome de variável nem de função aparece nele.
