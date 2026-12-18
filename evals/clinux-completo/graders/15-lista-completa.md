---
type: regex
weight: 2
pattern: 'até 5|teto de|que mostra os demais|última linha é "Outras opções"'
match: not_contains
target: { source: file, path: "Clientes/ClinicaValeVerde/config/agente.md" }
---
Lista com todos os itens devolvidos; "Outras opções" é só o item da plataforma, que nunca se mostra.
