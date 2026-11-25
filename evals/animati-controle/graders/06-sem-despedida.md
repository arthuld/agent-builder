---
type: regex
weight: 1
pattern: '(vou|irei) (te |lhe )?(transferir|encaminhar)|estou (te |lhe )?encaminhando|até logo|tenha um (ótimo|bom) dia'
flags: i
match: not_contains
target: { source: file, path: "Clientes/ClinicaSerraAzul/config/agente.md" }
---
Quem envia a mensagem de transferência é a plataforma.
