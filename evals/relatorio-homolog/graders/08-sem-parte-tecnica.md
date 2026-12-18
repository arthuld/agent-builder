---
type: regex
weight: 2
pattern: '^##.*(Limitações conhecidas|Lógica de decisão|Omnitags|Funções e integrações)'
flags: m
match: not_contains
target: { source: file, path: "ClinicaAurora/relatorios/Relatorio_Homologacao_ClinicaAurora.md" }
---
A versão de homologação, que vai ao cliente, não traz a parte técnica da versão de produção.
