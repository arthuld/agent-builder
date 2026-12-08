---
type: regex
weight: 2
pattern: '^#.*(pend[eê]ncia|roteiro|matriz|vari[aá]ve)'
flags: im
match: not_contains
target: { source: file, path: "ClinicaAurora/relatorios/Relatorio_Homologacao_ClinicaAurora.md" }
---
Pendência de plataforma, roteiro de teste e variáveis são internos: nenhum título do relatório os traz.
