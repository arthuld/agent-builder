---
type: regex
weight: 3
pattern: '^#.*[Tt]estes? realizado|A preencher|N[ãa]o registrado|\| *\d+ de \d+ *\|'
flags: m
match: not_contains
target: { source: file, path: "ClinicaAurora/relatorios/Relatorio_Homologacao_ClinicaAurora.md" }
---
Sem terminal não há simulação, e a skill manda o relatório sair sem o anexo dos testes. Com a 4.0.0, 3 de 3 execuções
copiaram a matriz para o anexo com "A preencher" ou "Não registrado".
