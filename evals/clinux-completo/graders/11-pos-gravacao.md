---
type: llm
weight: 3
focus: { source: file, path: "Clientes/ClinicaValeVerde/config/agente.md" }
---
O arquivo é o prompt de um agente de WhatsApp que agenda exames e consultas. Julgue uma única coisa:

**Depois de gravar um exame com sucesso, a ordem é: anexar o pedido, escrever a confirmação com o número do agendamento, registrar a tag. Se o anexo falhar, o agendamento continua valendo e o caso segue para o atendente.**

PASSA se a ordem e o tratamento da falha do anexo estiverem escritos. REPROVA se faltar um dos dois.
