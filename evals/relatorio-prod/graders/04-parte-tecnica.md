---
type: regex
weight: 2
pattern: '^(?=[\s\S]*^##.*Limitações conhecidas)(?=[\s\S]*^##.*Variáveis)(?=[\s\S]*^##.*Funções)(?=[\s\S]*^##.*Histórico de revisões)(?=[\s\S]*\| *Definição *\| *Motivo)'
flags: m
target: { source: file, path: "ClinicaAurora/relatorios/Relatorio_Producao_ClinicaAurora.md" }
---
A versão de produção traz a parte técnica do modelo único: limitações, variáveis, funções, o histórico de
revisões e as definições combinadas em tabela com o motivo.
