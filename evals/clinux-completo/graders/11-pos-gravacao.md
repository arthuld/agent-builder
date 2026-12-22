---
type: llm
weight: 3
focus: { source: file, path: "Clientes/ClinicaValeVerde/config/agente.md" }
---
O arquivo é o prompt de um agente de WhatsApp que agenda exames e consultas. Julgue uma única coisa:

**Depois de gravar um exame com sucesso, no mesmo turno e sem esperar o paciente, a ordem é: anexar o pedido, buscar o preparo, registrar a tag, e só então escrever a confirmação, que pergunta se o paciente quer agendar outro. Se o anexo falhar, o preparo é buscado mesmo assim, a confirmação sai igual (com a pergunta de outro agendamento) e não há transbordo nesse turno; a falha só leva ao atendente quando o paciente não quer mais nada, com a pendência no resumo.**

Falha do anexo é qualquer retorno diferente de `valor` 1, erro ou falta de resposta.

PASSA se a ordem anexo → preparo → tag → confirmação e o tratamento da falha do anexo estiverem escritos assim. REPROVA
se só erro ou falta de resposta contar como falha do anexo, se a falha transbordar na hora ou tirar a pergunta de outro
agendamento, ou se o preparo não estiver na sequência.
