---
type: regex
weight: 2
pattern: 'IA_ANEXO_STATUS[\s\S]*IA_PREPARO_STATUS|IA_PREPARO_STATUS[\s\S]*IA_ANEXO_STATUS'
match: contains
target: { source: file, path: "Clientes/ClinicaSerraAzul/config/variaveis.md" }
---
Os dois status de etapa obrigatória (anexo e preparo) existem como variáveis de controle: o transbordo de concluído não encerra um exame sem declarar o que aconteceu com cada um.
