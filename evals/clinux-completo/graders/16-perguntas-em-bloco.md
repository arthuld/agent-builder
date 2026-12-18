---
type: regex
weight: 2
pattern: 'uma pergunta por mensagem'
flags: i
match: not_contains
target: { source: file, path: "Clientes/ClinicaValeVerde/config/agente.md" }
---
Perguntas do mesmo assunto vão juntas: o WhatsApp cobra por mensagem.
