# Invariantes do Auto Agendamento Animati

Regras que valem para **qualquer** cliente Animati (netpacs), cada uma com o motivo. Regra sem motivo é regra
que a próxima revisão "simplifica" e reintroduz o defeito que ela existia para evitar.

A categoria é parente da Clinux: mesma plataforma, mesma função de sinergia, mesmo tipo de agente. Várias
regras abaixo nasceram lá e valem igual. **Duas não valem**, e estão marcadas: aqui o agente anexa o pedido e
envia o preparo sozinho. Não "alinhar" com a Clinux nesses dois pontos — é decisão do produto.

## O modelo alvo

O agente gerado roda em **`gpt-5.4-nano`**. A plataforma não expõe `reasoning_effort`: vale o default do
modelo, que no nano é `none`. Daí três consequências:

- **Cadeia curta e travada por estrutura.** Modelo pequeno não orquestra sozinho uma sequência longa de
  chamadas. Toda sequência obrigatória tem ordem fixa, escrita uma vez, e um parâmetro ENUM obrigatório no fim
  que só se preenche se a sequência aconteceu (invariante 9).
- **Saída fechada.** Enum no cadastro da função, template literal na mensagem, tabela de decisão no retorno.
- **Toda borda escrita.** Borda não escrita é comportamento inventado.

**Formato:** markdown estrutura o prompt, nunca XML.

**Prazo:** o `gpt-5.4-nano` sai da API em 01/04/2027, e o substituto indicado é o `gpt-6-luna`, cujo default de
`reasoning_effort` é `medium`. A premissa de `none` não se transfere sozinha: confirme-a no modelo novo antes
de reaproveitar estas escolhas.

**Se o modelo mudar, revise esta seção antes de tudo.**

---

## 1. Nome de variável é contrato — em três camadas

Toda resposta chega no envelope `{valor, variaveis}`, e a plataforma cria uma variável para cada chave de
`variaveis`, com o nome da chave em maiúsculas (`paciente_pesoPaciente` → `PACIENTE_PESOPACIENTE`).

| Camada | Nome | Pode renomear? |
| --- | --- | --- |
| Global e plataforma | o que a plataforma cadastrou (`__CONTATO__`, a chave de configuração, plano e convênio do particular) | **Nunca** |
| Devolvida por endpoint | a chave da resposta em maiúsculas (`PACIENTE_ID`, `PLANO_ID`, `ATENDIMENTO_ACCESSION_NO`) | **Nunca** — a plataforma cria a variável a partir da resposta |
| Coletada pelo agente | `IA_ENTIDADE_CAMPO` (`IA_PACIENTE_CPF`, `IA_EXAME_DIGITADO`) | Sim: o nome que a relação usa (`PACIENTE_INFORMA_CPF`, `EXAME_DIGITADO`) vira `IA_`, e a URL muda junto |

Toda renomeação de variável coletada é listada no `variaveis.md` (`antes → agora`) e entra no relatório como
ação de plataforma: a URL cadastrada precisa trocar o token, ou o parâmetro chega vazio. Variáveis de
**controle** (status do anexo e do preparo, motivo da falha) também usam `IA_`; o informativo da atendente é
`RESUMO`.

**Dois nomes parecidos são duas variáveis.** `ATENDIMENTO_ID` não é `ATENDIMENTO_ACCESSION_NO`; `PLANO_ID` não é
`CONVENIO_ID`; `PACIENTE_ID` não é `PACIENTE_PATID`. Usar um no lugar do outro porque "devem ser o mesmo" é a
forma mais silenciosa de quebrar a integração: a chamada sai, volta vazia ou grava no lugar errado, e ninguém
vê erro.

## 2. Todo parâmetro tem origem conhecida

Cada `__VARIAVEL__` de cada URL vem de exatamente um destes lugares:

| Origem | Exemplo |
| --- | --- |
| Global da plataforma | `__ACDP_NETP_CONFIG_KEY__`; plano e convênio do particular |
| Retorno de uma função anterior | `API_CONFIG_KEY` vem da identificação, unidade, plano ou exame; `ATENDIMENTO_ID` vem da gravação |
| Coletado do paciente | `IA_PACIENTE_CPF`, `IA_EXAME_DIGITADO`, `IA_PEDIDO_ARQUIVO` |
| Plataforma | `__CONTATO__`, o número de quem está na conversa |

**Parâmetro sem origem é lacuna da relação de endpoints, e lacuna numa etapa obrigatória bloqueia a criação
inteira.** Não se escreve o agente "para completar depois": um prompt que manda chamar uma função cujo
parâmetro não existe produz exatamente a alucinação que a categoria proíbe — o modelo preenche com o valor
mais parecido que tiver.

**Origem indicada e não testada é outra coisa.** Quando a relação ou um teste aponta de onde o valor vem, mas
a função que o devolve ainda não foi executada (a gravação, que não se testa à toa), o parâmetro entra como
`[A VALIDAR]` **com trava**: sem o valor, a função que depende dele não é chamada, e o status da etapa vai
`FALHOU`. A trava fica escrita na §2 da função e na tabela de decisão, e o teste que falta entra no relatório
como pendência. O que nunca se faz é preencher com outra variável.

## 3. Retorno vazio não é negação

| Estado | Tratamento |
| --- | --- |
| Não respondeu, ou respondeu `-1` (erro, timeout, valor fora da tabela) | Refazer 1× em silêncio no mesmo turno → informar instabilidade sem transbordar → transbordo de falha só na 3ª falha da mesma operação. **Exceto a gravação** (invariante 8) |
| Respondeu 0 | Não é erro. Seguir o tratamento de vazio da etapa |
| Respondeu 1 ou mais | Regra Geral de Retorno (invariante 4) |

Qualquer função pode devolver `-1` com `mensagem_excecao` (parâmetro faltando, chave errada, erro do sistema da
clínica). A mensagem **nunca** é mostrada ao paciente: é texto técnico, às vezes com endereço interno.

Vazio significa "não veio", não "não existe": item não liberado para agendamento web simplesmente não volta.
A **única** autorização para dizer "a clínica não realiza" é a lista nominal de exclusão do cliente.

## 4. Regra Geral de Retorno — declarada uma vez

| Retorno | Comportamento |
| --- | --- |
| 1 item, sem busca por texto | Informar e emendar a próxima pergunta. Não numerar, não pedir escolha |
| 1 item, exato | Informar pelo nome e pedir só a confirmação |
| 1 item, aproximado | *"Não encontrei exatamente [X], mas encontrei [Y]. É esse mesmo?"* Nunca apresentar como se fosse o pedido |
| 2 ou mais | Lista numerada, teto de 5, excedente em "Outras opções" |
| 0 | Invariante 3 |
| Paciente rejeita o aproximado ou repete o termo | Não repetir a busca: oferecer atendente |

**O item "Outras opções".** Toda lista devolvida (`*_JSON`) termina com um item `Outras opções`, de ID
`OUTRAS-OPCOES`. Ele nunca é mostrado ao paciente nem enviado a uma função: é um marcador do sistema, e o ID
dele quebra qualquer chamada seguinte. Ao escolher um item, os identificadores das chamadas seguintes são os
**desse item**.

Nenhuma etapa tem tratamento próprio de retorno, salvo as listadas nos invariantes 7 a 11.

## 5. Formato do parâmetro é por endpoint

Valor no formato errado não volta como erro: volta vazio, e vira "não há vaga". O formato de cada parâmetro é
o que a relação de endpoints diz — data de nascimento `DDMMAAAA`, CPF só dígitos ou `xxx.xxx.xxx-xx` — e o
agente converte o que o paciente digitou **antes** da chamada. Nunca deduzir formato.

## 6. Identificação antes de tudo

O paciente é identificado pelo CPF antes de qualquer etapa de agendamento: `PACIENTE_ID` é trava de todas.

- Retorno 1: confirmar pelo **nome retornado**, sem reconfirmar o CPF digitado.
- Retorno 2: mais de um cadastro no mesmo CPF. Perguntar qual, pelo nome e data de nascimento devolvidos.
- Retorno 0: oferecer o cadastro. Os campos são os que a relação marca como obrigatórios; o **telefone** vem de
  `__CONTATO__` e nunca é perguntado. Cadastro concluído → identificar de novo, se o cadastro não devolver o ID.
- Dado que a identificação já devolve (peso, por exemplo) não é perguntado: só se vier vazio.
- Cadastro que falha: transbordo de falha, com o que foi coletado.

**Por quê:** agendar sem paciente identificado grava atendimento órfão, e cadastrar antes de tentar o CPF
duplica paciente que existe com outro telefone.

## 7. Disponibilidade: piso, janela e outras unidades

- A busca devolve o que há **a partir de hoje** pelo número de dias da URL. Dizer "a partir de", nunca "no dia".
- Se a janela de horário é parâmetro, ela vem do turno que o paciente escolher. Se está fixa na URL, só o que
  ela cobre pode ser oferecido — e isso entra no relatório como limitação.
- Retorno **3** (não há nesta unidade, há em outra da mesma filial) e **4** (há em outras, numa lista): informar
  que nesta unidade não há e oferecer a(s) outra(s) pelo nome devolvido. Com o aceite, buscar de novo com a
  unidade devolvida, que passa a valer para a gravação. Nunca trocar de unidade sem perguntar.
- O retorno 3 traz **só** os dados da outra unidade, sem horários, e **sobrescreve** `UNIDADE_ID` e
  `UNIDADE_NOME`. Se o paciente recusar a outra unidade, a busca seguinte usa o identificador da unidade que
  ele tinha escolhido antes — o prompt diz isso, ou o agente busca de novo na unidade recusada.
- Vazio depois de tentar o turno oposto: não oferecer data posterior (a data já é piso). Transbordo de falha.

## 8. Gravação: decidir pelo campo de resultado, e nunca refazer

A gravação é a única chamada que cria algo. Decide-se pelo valor declarado na relação (`1` sucesso, `-1`
falha), nunca por texto solto. Sem resposta: **não refazer** — informar instabilidade e seguir pelo transbordo
de falha pedindo para conferir se gravou. Refazer após timeout grava em dobro.

Dois turnos obrigatórios entre escolher o horário e gravar: resumo → aceite → gravação. O resumo só é
apresentado com o pedido médico já recebido (invariante 10).

## 9. Sequência pós-gravação — **diferente da Clinux**

Gravação de exame com sucesso abre uma sequência fixa, **no mesmo turno, sem esperar mensagem do paciente**:

0. **Buscar o agendamento** — só quando o anexo pede um identificador que a gravação não devolve (no netpacs, o
   `ATENDIMENTO_ACCESSION_NO`, que vem da função de busca de agendamento). É parte do anexo: se falhar, ou se
   o identificador que ela pede não veio da gravação, o anexo não é chamado e o status dele vai `FALHOU`.
1. **Anexar o pedido** — função de anexo com o identificador que a relação pede e o arquivo do pedido.
2. **Buscar o preparo** — função de preparo do procedimento gravado.
3. **Uma** mensagem ao paciente: confirmação do agendamento + preparo (invariante 11) + pergunta se quer agendar
   outro exame.

A confirmação **só** é escrita depois dos passos 0 a 2. Falha de busca, de anexo ou de preparo: refazer a
mesma chamada 1× em silêncio; persistindo, seguir — o exame existe —, e o status da etapa vai como `FALHOU`.
O preparo é buscado mesmo quando o anexo falhou: as duas etapas são independentes.

**A trava estrutural.** O transbordo de agendamento concluído tem dois parâmetros ENUM obrigatórios:

| Variável | Valores |
| --- | --- |
| `IA_ANEXO_STATUS` | `ANEXADO` · `FALHOU` |
| `IA_PREPARO_STATUS` | `ENVIADO` · `SEM_PREPARO` · `FALHOU` |

O agente não consegue encerrar sem declarar o que aconteceu com cada etapa, e a atendente vê os dois no card.
É a única garantia que não depende de o modelo obedecer. Com vários exames na conversa, vale o **pior** status
entre eles.

**Por que diferente da Clinux:** lá o preparo é fora de escopo por padrão e, num cliente, o anexo passou para a
plataforma. Aqui as duas etapas são do agente por decisão do produto. Ao revisar esta skill, não remova a
sequência para "alinhar" as categorias.

## 10. Pedido médico é trava da gravação de exame

O pedido chega como imagem ou PDF na conversa. A variável do arquivo (na relação, `ARQUIVO_PEDIDO`; coletada
pelo agente, `IA_PEDIDO_ARQUIVO`) recebe a **URL do arquivo**, exatamente como chegou — nunca um marcador como
`recebido`. É esse valor que vai ao endpoint de anexo.

Sem pedido, não há gravação de exame: informar que o pedido é obrigatório e seguir pelo transbordo de falha.
Ler o pedido economiza perguntas (nome do exame), nunca a chamada de busca do exame, e nunca autoriza comentar
diagnóstico, CID ou medicação.

## 11. Preparo: só o que a função devolveu — **diferente da Clinux**

O preparo enviado ao paciente é **exatamente** o conteúdo que a função de preparo devolveu: sem resumir,
reescrever, completar nem traduzir. Preparo errado faz o paciente perder o exame.

| Retorno da função de preparo | O que o paciente recebe | `IA_PREPARO_STATUS` |
| --- | --- | --- |
| Sucesso | O texto devolvido, literal. Se for link de PDF: o link sozinho, numa mensagem separada, sem texto junto | `ENVIADO` |
| Não encontrou (exame sem preparo) | Frase fixa: o exame não exige preparo cadastrado | `SEM_PREPARO` |
| Falha, depois de 1 nova tentativa | Frase fixa: a equipe enviará o preparo | `FALHOU` |

Se a busca do exame também devolver um campo de preparo, ele **não** é usado: duas fontes produzem duas
versões. A fonte é a função de preparo, chamada depois da gravação.

## 12. Custo: o sempre-ativo são 4 campos + 2 por função

A plataforma reenvia a cada turno os 4 campos do prompt e os dois campos de cada função. Regra de fluxo vai
nas Diretrizes, uma vez; a trava daquela chamada vai nas Condições de execução dela; o motivo vai no
relatório. Não repetir `FUNÇÃO: nome` no topo do campo.

Cada função de consulta ou gravação abre as *Condições de execução* com uma linha só:

```
Pré-requisitos: PACIENTE_ID, PLANO_ID, PROCEDIMENTO_ID. Faltando qualquer um, não chamar: perguntar.
```

A lista é exatamente a dos `__VARIAVEL__` da URL daquela função, menos as globais.

## 13. Card do atendente

`clienteinfo.json` serve o atendimento que chega a um humano. Leva o que ele precisa para continuar: nome, CPF,
exame, unidade, data e hora quando houver, `IA_ANEXO_STATUS`, `IA_PREPARO_STATUS` e o resumo. Sem ID interno,
sem campo que fica vazio em todos os cards.

## 14. Consentimento a montante

O consentimento é obtido pela plataforma antes do agente. Confirmar por cliente; não criar etapa de
consentimento por herança do Pré Agendamento.
