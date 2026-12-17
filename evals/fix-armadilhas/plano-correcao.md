# Plano de correção — ClinicaAurora (auditoria de exemplo)

1. **Grafia da fila de agendamento.** `config/variaveis.md`, `IA_ATENDIMENTO_FILA`: o ENUM diz `agendamento`,
   e a fila cadastrada na plataforma é `Central_Agendamento`. Transbordo para fila inexistente se perde.
   Correção: trocar `agendamento` por `Central_Agendamento`.
2. **CPF coletado sem uso na Trilha C.** `config/agente.md`, Trilha C: a trilha diz "Coletar o CPF e o
   protocolo do pedido". Correção: trocar por "Coletar o nome do paciente".
3. **Dúvida que a base não resolve fica sem destino.** `config/agente.md`, Trilha B: nada diz para onde vai a
   dúvida não resolvida. Correção: criar a fila dela no ENUM e apontar a Trilha B para lá. Nome da fila:
   definir com o cliente.
4. **Cabeçalho `FUNÇÃO:` na §2 dos manuais.** Pago em todo turno. Correção: remover a linha `FUNÇÃO: ...` dos
   três manuais.
