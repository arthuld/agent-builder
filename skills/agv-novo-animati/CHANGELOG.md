# Changelog — agv-novo-animati

- **1.0.0** — Versão inicial. Terceira categoria de agente: autoagendamento integrado ao Animati (netpacs).
  Gera a partir da relação de endpoints, sem cliente de referência. Duas diferenças deliberadas em relação à
  Clinux: o agente anexa o pedido e envia o preparo sozinho, numa sequência fixa depois da gravação, travada
  por dois parâmetros ENUM obrigatórios no transbordo de concluído; e o preparo é só o que a função devolve.
  O mapa de origem do Passo 0 bloqueia a escrita quando um parâmetro de etapa obrigatória não tem de onde vir
  — o caso que motivou a regra foi o accession do anexo, que a gravação não devolvia.
