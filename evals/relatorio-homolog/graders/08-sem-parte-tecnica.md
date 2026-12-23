---
type: regex
weight: 2
pattern: '^##.*(Limitações conhecidas|Lógica de decisão|Omnitags|Funções e integrações)'
flags: m
match: not_contains
target: { source: file, path: "ClinicaAurora/relatorios/Relatorio_Homologacao_ClinicaAurora.md" }
---
O relatório é um só e vai ao cliente: não traz a parte técnica que a versão de produção tinha até a 4.0.0.
