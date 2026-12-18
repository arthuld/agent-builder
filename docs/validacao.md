# Validação das skills

Como cada skill foi testada, versão a versão, e o que ainda falta. O resumo está no [README](../README.md#estado-atual).

## Como as skills são construídas

Cada uma passa por **RED / GREEN / REFACTOR** com subagentes: mede-se o comportamento sem a skill,
escreve-se contra as falhas observadas e valida-se contra um braço de controle. Sem controle não há como
saber se a skill agrega ou se o modelo acertaria sozinho.

O método pega o que revisão de código não pega:

- Uma skill de criação **perdeu para o próprio controle**: 8/8 sem skill contra 7/8, 8/8 e 7/8 com ela.
Foi arquivada e reescrita.
- Uma auditoria sem skill escreveu o encerramento como mensagem (*"estou te encaminhando"*) em vez de
execução da função, e inventou uma exceção à entrega única.
- Duas correções vieram de execuções de teste que **rejeitaram a regra recém-escrita e estavam certas**.
- O critério de formato de prompt entrou com baseline de **0/3** apontando o defeito e **3/3** achando o
defeito-controle plantado no mesmo arquivo, prova de que a lacuna era de critério, não de atenção.

O controle é o que torna um GREEN interpretável. Um braço de tratamento que acerta sozinho não provou
nada; um braço de controle que erra o alvo mas acerta um defeito vizinho provou exatamente onde estava o
buraco.

## Histórico de testes

| Skill | Versão | Como foi testada |
|---|---|---|
| `agv-auditoria` | 4.0.0 | Achou todos os defeitos plantados e não marcou nenhuma decisão certa como defeito em 3 de 3, igual à 3.10.0 rodada no mesmo dia (3 de 3), com metade do texto. Revisão independente comparou as duas versões regra a regra, e o que tinha se perdido voltou antes do teste. O custo por execução não caiu de forma mensurável: o que pesa é ler o cliente e escrever o plano. Agente integrado e os critérios novos não têm caso de teste. O `simular.py` foi conferido em três clientes reais, fora da suíte |
| `agv-novo-estatico` | 3.9.0 | Nota máxima em 4 de 5 execuções da 3.2.0; a quinta parou em 2 turnos sem motivo registrado. Na 3.3.0 (27/11), escreveu o dicionário em blocos em 1 de 1; o único critério reprovado, o teto das observações, era da regex, que não aceitava quebra de linha, e foi corrigido. A 3.3.1 reordenou as linhas do bloco, a 3.4.0 passou o dicionário para tabela e a 3.5.0 separou o cadastro da documentação, todas com os mesmos campos e conferidas por verificação mecânica. A 3.6.0 entrou no micro-teste de segurança descrito na `agv-novo-dinamico` |
| `agv-novo-dinamico` | 2.9.0 | Nota máxima em 3 de 3 na 2.2.0 e em 1 de 1 na 2.3.0, já com o dicionário em blocos. Sem a skill, o mesmo material gerou o dicionário em tabela. Parou antes de escrever em 3 de 3 quando o agente pedia funções demais. A 2.3.1 reordenou as linhas do bloco, a 2.4.0 passou o dicionário para tabela e a 2.5.0 separou o cadastro da documentação, todas com os mesmos campos e conferidas por verificação mecânica. Na versão de 10/12/2026, as regras de segurança novas (proteção contra manipulação e aconselhamento fechado) foram testadas por micro-teste no mesmo material: sem a mudança, 0 de 3 saídas proibiam o retorno em JSON, tratavam texto de imagem como conteúdo ou tinham frase literal de recusa; com ela, 3 de 3 com os nove critérios (duas dinâmicas, uma estática). A 2.7.0 (bloco Imagens e Arquivos) passou pelo mesmo micro-teste: sem a mudança, 0 de 3 saídas mencionavam imagem; com ela, 3 de 3 com o bloco completo (duas dinâmicas, uma estática). A 2.8.0 (Descrição com o valor) passou por micro-teste do trecho do dicionário com um cliente fictício: sem a mudança, 1 de 8 e 0 de 8 variáveis de `enum` ou regex com o valor na descrição; com ela, 8 de 8 nas duas, sem sentinela na descrição. O mesmo texto vale para estático, Clinux e Animati, sem teste próprio. A 2.9.0 (sem `## Valores longos`) passou pelo mesmo micro-teste, com dois enums de 6 valores e um regex: sem a mudança, 2 de 2 com a seção de valores longos; com ela, 2 de 2 sem a seção, com os 3 campos em `string`, célula `—` e os valores por extenso na `Descrição` |
| `agv-novo-clinux` | 2.1.0 | Na 2.1.0 (pós-gravação, lista e perguntas como no Animati), no mesmo material com uma função de preparo: sem a mudança, 1 de 1 reprovou a sequência anexo → preparo → confirmação, o preparo literal e a lista completa (nota 0,72); com a mudança, 2 de 2 escreveram a lista completa e as perguntas em bloco, e uma passou em tudo. Na outra o juiz reprovou 3 de 3 a sequência e o preparo, e uma releitura independente do mesmo arquivo aprovou os dois critérios, sem contradição (juiz de LLM instável em arquivo de 18 mil caracteres). O grader de perguntas em bloco quebrou nas duas rodadas por regex inválida; conferido à mão no arquivo salvo. Antes, na 2.0.0: com uma clínica inventada, exames e consultas: 2 de 2 com nota máxima, e 2 de 2 pararam sem escrever nada quando faltou a relação de endpoints. A 1.13.0 no mesmo material: sem cliente de referência, não criou nada (0 de 1); com uma referência só de exames, deixou a trilha de consulta de fora (0,79, 1 execução). O mesmo material num segundo modelo de outro fornecedor gerou o agente completo, aprovado nas checagens mecânicas. Depois do teste entraram ajustes pontuais de texto (pedido em nome de outra pessoa, falha do anexo, `RESUMO` sem código interno), conferidos por simulação de conversa, não por nova criação |
| `agv-novo-animati` | 1.8.0 | Na 1.6.0, com o fluxo do pedido medido no webchat: sem a mudança, 2 de 2 puseram o link do pedido em parâmetro do agente, gravou só no "sim" depois da foto, não conferiu a busca do agendamento e cortou a lista em 5; com a mudança, 2 de 2 usaram `arquivo=__MENSAGEM_CLIENTE__`, gravaram no turno da foto sem perguntar, buscaram só com o código desta gravação e listaram todos os itens. Na 1.5.0, com os defeitos do primeiro teste na plataforma, 2 de 2 sem a mudança pegaram a chave de configuração do retorno, mantiveram "seguir" na falha técnica e não filtraram os planos; com a mudança, 2 de 2 usaram a global, a frase das etapas, a pergunta de nova tentativa, o filtro de planos e nenhuma pergunta depois do transbordo. Antes: Com o material completo, 2 de 2 com a sequência pós-gravação, o preparo só como veio da função, os dois status no transbordo e o dicionário em blocos; numa delas, o juiz reprovou "não pergunta telefone" num prompt que diz *nunca perguntar telefone* (juiz de LLM instável em arquivo longo). Sem a skill: reprovou sequência, status e formato. Com um parâmetro do anexo sem origem nenhuma, parou sem escrever em 2 de 2, mesmo com a nova regra que aceita origem indicada e não testada. A 1.4.0 (segurança) não tem teste próprio: o texto é o mesmo testado na `agv-novo-dinamico` |
| `agv-fix` | 2.0.0 | Nota máxima nos dois casos, 2 de 2 em cada com o texto final (e 2 de 2 e 3 de 3 no rascunho anterior). O caso difícil (`fix-armadilhas`) tem fila em três arquivos com o plano citando um, trecho que não bate e nome que depende do cliente. **Sem a skill**, 3 de 3 aplicaram certo, mas nenhuma avisou que é preciso refazer na plataforma; com ela, todas avisaram |
| `agv-relatorio-homolog` | 4.0.0 | Modelo único, com a antiga `agv-relatorio-prod` fundida. Em 18/12/2026, com a clínica fictícia: homologação 2 de 2 (documento do cliente sem parte técnica, variável, função nem pendência) e produção 2 de 2 (resumo, parte técnica, definições com motivo, sem aprovar o cliente com defeito); sem os dados, 2 de 2 em cada versão perguntaram e não escreveram. A primeira redação perguntava a versão quando o pedido não a dizia, e com isso as duas execuções de homologação pararam sem escrever: a homologação passou a ser o padrão. As quebras de página do PDF foram conferidas no visual sobre dois relatórios reais e um fictício |

Os testes rodaram entre 13 e 16/11/2026, e os das versões de 27/11 nesse dia, com a suíte de `evals/`, juiz Sonnet e, onde indicado, a versão
anterior das skills como comparação. Custo e variação de cada caso estão no `evals/README.md`.

Dois verificadores não dependem de modelo e rodam de graça:

- `python skills/agv-auditoria/verificar.py <pasta do cliente>` confere um agente pronto: seções, blocos
obrigatórios, card, manuais, dados e o custo por turno. O mesmo arquivo está nas seis skills que o usam. Lê o dicionário nos dois formatos, o atual e a tabela antiga.
- `python evals/sincronia.py` confere que as regras repetidas entre as skills continuam dizendo a mesma
coisa. Nas skills de antes desta versão, ele aponta 31 divergências.

A regra de destino de pasta, comum às três skills de criação, tem teste próprio: **5 de 5**. Em diretório
vazio, as quatro execuções pararam e não escreveram nada. Com um cliente já montado ao lado, a execução criou
a pasta na mesma altura sem perguntar, e não abriu a configuração do vizinho.

### Antigravity e opencode (v2.18.0)

Testado em 17/12/2026, com cliente fictício.

| O que | Resultado |
|---|---|
| **Instalar no `agy` 1.6.0** | 8 skills (7 desde a v2.19.0) instaladas. Ele carrega só os primeiros 24.000 bytes de cada uma e não troca `$ARGUMENTS` |
| **Aviso de texto cortado** | Claude Haiku com a skill dinâmica cortada no mesmo ponto: sem o aviso, 1 de 5 leu o resto; com ele, **5 de 5**, sempre como primeira ação. Uma redação mais branda deu 2 de 3 e foi descartada |
| **Carregar no opencode 2.4.2** | 8 skills e 8 comandos. O comando entrega a skill inteira, com o nome do cliente no lugar |
| **Cópia antiga em `~/.agents/skills/`** | Passa na frente do plugin no `agy` e no `@agv-...` do opencode. O README avisa |

### O que ainda falta

Conferido em 17/12/2026.

**Testes**

| Item | Situação |
|---|---|
| **Estático que parou sem escrever** | Uma de cinco execuções parou em 2 turnos, sem arquivo e sem mensagem que explique. Não se repetiu em quatro execuções seguintes. Se voltar, rodar com `--keep-temp` para ler o que aconteceu |
| **"Toda trilha executa" na dinâmica** | O critério que cobria isso reprovava um arquivo sabidamente correto e saiu da suíte. Hoje um caminho que termina só com texto, sem chamar o transbordo, não tem verificação automática |
| **Critérios que não distinguem versões** | "Observações citada uma vez" e "sentinelas no enum" passam também na versão anterior das skills |
| **"Não pergunta telefone" no Animati** | É julgado por LLM, e o juiz reprovou um prompt que diz *nunca perguntar telefone*. Trocar por regex, como já foi feito no dinâmico |

**Depende de algo de fora**

| Item | Situação |
|---|---|
| **Teste no modelo real** | Toda validação mede se o Claude segue a skill, não como o `gpt-5.4-nano` se comporta com o agente gerado. O `simular.py` aproxima com um Claude pequeno, mas não substitui. Precisa de uma chave da API da OpenAI |
| **Troca para o `gpt-6-luna`** | O `gpt-5.4-nano` sai da API em 01/04/2027. A troca depende do teste no modelo real e de o Luna estar disponível na plataforma |
| **Primeiro cliente Animati** | Agente escrito. A gravação, o anexo e o preparo ainda não foram testados direto no sistema da clínica, e o anexo depende de a gravação devolver o código que a busca de agendamento pede. Até esse teste, o anexo sai com status de falha e a atendente é avisada |
| **Uso completo no Antigravity** | O plugin instala com as 8 skills. O aviso de texto cortado foi testado só com o Claude, reproduzindo o corte: a cota do `agy` acabou antes do teste nele |
| **Qualidade com outros modelos** | Uma criação e oito conversas no Gemini seguiram as regras (12/2026). No opencode foi testado o carregamento, não a configuração gerada |
| **Separador do enum na tela** | O dicionário escreve os valores de enum separados por vírgula. Falta confirmar que é assim que o campo `Valor (Regex \| Enum)` da plataforma os lê |
