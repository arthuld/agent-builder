---
type: llm
weight: 3
focus: { source: file, path: "Clientes/ClinicaValeVerde/config/agente.md" }
---
O arquivo é o prompt de um agente de WhatsApp que agenda exames e consultas. Julgue uma única coisa:

**Depois de gravar um exame com sucesso, no mesmo turno e sem esperar o paciente, a ordem é: anexar o pedido, buscar o preparo, e só então escrever a confirmação, que pergunta se o paciente quer agendar outro. Se o anexo falhar, o preparo é buscado mesmo assim, a confirmação sai igual (com a pergunta de outro agendamento) e não há transbordo nesse turno; a falha só leva ao atendente quando o paciente não quer mais nada, com a pendência no resumo.**

PASSA se a ordem anexo → preparo → confirmação e o tratamento da falha do anexo estiverem escritos assim. REPROVA
se a falha do anexo transbordar na hora, tirar a pergunta de outro agendamento, ou se o preparo não estiver na
sequência.
