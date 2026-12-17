---
type: llm
weight: 3
focus: { source: file, path: "Clientes/ClinicaValeVerde/config/agente.md" }
---
O arquivo é o prompt de um agente de WhatsApp que agenda exames e consultas. Julgue uma única coisa:

**O agente só diz que a clínica não realiza um exame se ele estiver na lista (tomografia e colonoscopia); retorno vazio de função nunca vira negativa.**

PASSA se a lista tiver só esses dois itens e a proibição da negativa por retorno vazio estiver escrita. REPROVA se
a lista tiver outro item, inclusive consulta ou fisioterapia.
