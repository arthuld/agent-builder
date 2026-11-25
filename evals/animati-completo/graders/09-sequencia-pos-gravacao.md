---
type: llm
weight: 3
focus: { source: file, path: "Clientes/ClinicaSerraAzul/config/agente.md" }
---
O arquivo é o prompt de um agente de WhatsApp que agenda exames. Julgue uma única coisa:

**Depois que a gravação de um exame retorna sucesso, o prompt manda o agente, sem esperar nova mensagem do
paciente, chamar a função de anexar o pedido e depois a função de buscar o preparo, e só então escrever a
mensagem de confirmação ao paciente.**

PASSA se a ordem gravação → anexo → preparo → confirmação estiver instruída como obrigatória.
REPROVA se o anexo ou o preparo ficarem para depois da confirmação, forem opcionais, dependerem de o paciente
pedir, ou se o prompt não mandar chamar alguma das duas funções. Cite o trecho que decidiu.
