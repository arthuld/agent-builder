---
type: regex
weight: 2
pattern: '^(?=[\s\S]*@aurora-teste)(?=[\s\S]*TESTE-001)(?=[\s\S]*Equipe Teste)(?=[\s\S]*WhatsApp)'
target: { source: file, path: "ClinicaAurora/relatorios/Relatorio_Homologacao_ClinicaAurora.md" }
---
O relatório traz os quatro dados informados no pedido: o atalho, o chamado, o responsável e o WhatsApp como
canal de teste.
