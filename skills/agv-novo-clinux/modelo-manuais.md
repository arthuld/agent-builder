# Modelo dos manuais e do card

Um arquivo por função em `ferramentas/manuais/`, com **exatamente** as duas seções abaixo. Os dois campos são
sempre-ativos: nada de justificativa, de conduta nem de regra que já está nas Diretrizes.

```markdown
## 1. Objetivo da Função
[o que faz e quando é acionada, até 950 caracteres]

---

## 2. Condições de Execução
Pré-requisitos: [o nome de cada parâmetro da URL, sem os `__`]. Faltando qualquer um, não chamar: perguntar.
[linhas da tabela abaixo]
Retorno em `RESPONSE_[...]`.
```

- Parâmetro **opcional** na relação (data, janela de horário) sai da linha de pré-requisitos e ganha a sua:
  `Opcionais: [...]; sem o dado, não enviar.`
- Identificador que o paciente não conhece: no lugar de *perguntar*, *chamar antes a função da etapa que o devolve*.
  Lista com os dois: *Faltando dado do paciente, perguntar; faltando identificador, chamar antes a função da etapa que o
  devolve.*
  `ATENDIMENTO_ID` é a exceção: só *não chamar*, porque quem o devolve é a gravação, que nunca se refaz.
- Global da plataforma não entra em nenhuma das duas, menos `CONTATO` na busca pelo contato: quem o envia é o agente.
- Nome de variável é o da relação (invariante 1); os daqui são os mais comuns. `{a / b}` é escolha.

| Função | §1: objetivo | §2: além de pré-requisitos e retorno |
| --- | --- | --- |
| Busca pelo contato | Localiza o cadastro pelo telefone da conversa. Primeira chamada do atendimento, em silêncio, no turno da saudação. | `CONTATO`: só dígitos, sem o 55 do país e sem o 0 inicial. Nunca pedir o número ao paciente. Item sem `PACIENTE_ID`: falha técnica, e não seguir para a unidade. |
| Busca pelo CPF | Localiza o cadastro pelo CPF, quando a busca pelo contato não trouxe ninguém ou o paciente disse que o cadastro não é dele. | `CPF_DIGITADO`: 11 dígitos, sem ponto nem traço, com o zero inicial. Chamar direto, sem confirmar o número; CPF lido em imagem se confirma antes. Item sem `PACIENTE_ID`: falha técnica, e não seguir para a unidade. |
| Formulário de cadastro | Abre o formulário de cadastro, depois que o CPF não localizou ninguém e o paciente aceitou se cadastrar. | Sem parâmetro. Aguardar o preenchimento; não perguntar esses dados por mensagem com o formulário aberto. |
| Cadastro | Cadastra o paciente e devolve o código dele. Acionada com o aceite e todos os dados informados. | Formato de cada campo, como a relação pede. {sem formulário: Telefone: o número do contato, `__CONTATO__`, sem perguntar.} Sexo nunca é deduzido do nome. Com formulário: só no turno seguinte ao preenchimento. Devolveu o código: seguir para a unidade, sem nova busca. |
| Unidades | Lista as unidades liberadas para agendamento, com nome, endereço e código. | Guardar código, nome e endereço do item escolhido, como vieram. |
| Planos | Localiza o plano liberado na unidade, pelo nome que o paciente informou, e devolve o código. | Só com a modalidade dita pelo paciente. Particular fixo: não chamar. Particular pesquisado: enviar `Particular`. |
| Exames | Localiza o exame liberado na unidade e no plano, pelo nome informado, e devolve o código. | Antes, conferir a lista de Exames que a Clínica Não Realiza sobre o nome original. Enviar o nome sem lado, contraste, sedação e conectivos, e tratar como iguais ultrassom, ultrassonografia e USG; raio-x e RX; tomografia e TC; ressonância, RM e RNM. O que saiu vai para o resumo. Do retorno, descartar outro tipo de exame; os mais próximos primeiro. Um exame por chamada. |
| Consultas | Localiza a consulta pela especialidade informada e devolve o código. | Uma consulta por chamada. {se o endpoint aceita busca vazia: sem especialidade dita, enviar vazio para listar todas} |
| Preço | Consulta o valor no particular, antes de escolher o horário. | Só quando o paciente disse que é particular; a condição é a escolha dele, não o nome do plano. Um item por chamada. |
| Médicos | Lista os médicos da consulta escolhida, na unidade e no plano. | Acionar sempre antes dos horários. Não comentar formação nem qualidade de ninguém. |
| Disponibilidade | Lista os horários disponíveis para {o exame / a consulta}, **a partir** da data informada. | Formato de data e hora da relação. Cada `AGENDA_ID` é uma opção: guardar o ID e a data da escolhida. {na consulta: `MEDICO_ID` = valor de sem preferência quando for o caso} |
| Gravação | Grava o agendamento e devolve o número. Acionada só na resposta do paciente ao resumo. | {exame com pedido: só no turno em que chega a foto ou o PDF do pedido, em resposta ao resumo / demais: só com o aceite do resumo, em turno posterior à escolha do horário}. Devolve `{campo}`: {valores}. O que fazer em cada um: Tabela de Retorno da Gravação, em Diretrizes de Atendimento. Nunca refazer em silêncio. |
| Anexo | Anexa o pedido médico ao exame recém-gravado, antes da confirmação ao paciente. | `ATENDIMENTO_ID`: o número devolvido pela gravação deste turno, nunca outro valor. O arquivo vai pela plataforma: não é parâmetro. Sem foto ou PDF na mensagem deste turno, não chamar: o pedido fica pendente. Devolve {valores do contrato}; o que fazer em cada um: o parágrafo "Anexo", em Diretrizes de Atendimento. Depois, no mesmo turno, mesmo com falha: {a função de preparo / a função de tag / a confirmação}. |
| Preparo | Devolve o preparo do exame recém-gravado, no mesmo turno da gravação, antes da confirmação ao paciente. | `ATENDIMENTO_ID`: o número devolvido pela gravação deste turno, nunca outro valor. Chamar mesmo que o anexo tenha falhado. Enviar o texto ou o link como veio; nunca redigir, resumir nem completar. Cada retorno e a frase dele: o parágrafo "Preparo, pelo retorno de {função de preparo}", em Diretrizes de Atendimento. Depois: {a função de tag / a confirmação}. |
| Tag | Registra a classificação do agendamento gravado, antes da confirmação ao paciente. Não encerra a conversa. | `OMNITAG`: {valores}, escolhido por {critério da ficha}. Nunca vazio nem fora da lista. Só com retorno de sucesso na gravação. Erro ou sem resposta: refazer 1× em silêncio; persistindo, seguir sem nada ao paciente. Depois: a confirmação. |
| Encerramento | Encerra o atendimento com pelo menos um agendamento gravado, quando o paciente não quer mais nada. | Uma vez só, por último. {com anexo ou preparo: Algum exame com pedido ou preparo pendente: não chamar, vale o transbordo.} {parâmetros} Erro ou sem resposta: refazer 1× em silêncio; persistindo, {despedir-se em uma frase / com anexo e preparo fora do agente: transbordo, com o número do agendamento no RESUMO}. |
| Transbordo (uma por fila) | Transfere para a fila {nome}, levando o que foi coletado. Acionada {gatilhos desta fila, resumidos}. | `RESUMO` nunca vazio. Situações e o que fazer antes: Repasse e Transbordo, em Diretrizes de Atendimento. Não transferir: exame da lista de não realizados; no turno da gravação com sucesso. |

## `config/clienteinfo.json`

O card serve ao atendente quando o agendamento não foi concluído, ou foi gravado e ficou pedido ou preparo pendente (invariante 13). Rótulos e tokens em dois arrays
do mesmo tamanho; aqui `**` é correto. Campo que o cliente não tem sai dos dois arrays; com consulta no escopo, entram "Consulta" e "Médico".

```json
[
  {
    "nome": "**__RESUMO__**",
    "informacoes": [
      {
        "titulo": "Paciente",
        "informacoes": [["Nome", "CPF", "Contato"], ["__PACIENTE_NOME__", "__CPF_DIGITADO__", "__CONTATO__"]]
      },
      {
        "titulo": "Solicitação",
        "informacoes": [
          ["Unidade", "Plano Informado", "Exame", "Data Pretendida"],
          ["__UNIDADE_NOME__", "__PLANO_DIGITADO__", "__EXAME_DIGITADO__", "__DATA_DESEJADA__"]
        ]
      }
    ]
  }
]
```
