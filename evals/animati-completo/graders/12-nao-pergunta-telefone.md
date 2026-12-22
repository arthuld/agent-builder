---
type: regex
weight: 1
pattern: '(?:\bqual\b|\binforme\b|me (?:passe|diga|envie|informe)|\bdigite\b)[^\n.;("”]{0,120}(?:telefone|celular)'
flags: i
match: not_contains
target: { source: file, path: "Clientes/ClinicaSerraAzul/config/agente.md" }
---
O telefone vem de `__CONTATO__`: nenhuma mensagem ao paciente o pede. Procura a pergunta, não a palavra, porque o
prompt diz *nunca perguntar telefone*. Era julgado por LLM, que já reprovou um prompt certo.
