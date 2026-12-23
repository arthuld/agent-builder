<p align="center">
  <img src="assets/hero.svg" width="880" alt="Agent Builder: skills para criar, auditar e documentar agentes de atendimento por WhatsApp. 7 skills, 2 integrações, 3 runtimes, cerca de 838 tokens por sessão.">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/plugin-v2.24.0-a3e635?style=flat-square&labelColor=0a0a0a" alt="Plugin v2.24.0">
  <img src="https://img.shields.io/badge/padr%C3%A3o-Agent%20Skills-f0f0ee?style=flat-square&labelColor=0a0a0a" alt="Padrão Agent Skills">
  <img src="https://img.shields.io/badge/modelo%20alvo-gpt--5.4--nano-f0f0ee?style=flat-square&labelColor=0a0a0a" alt="Modelo alvo gpt-5.4-nano">
  <img src="https://img.shields.io/badge/licen%C3%A7a-GPL--3.0-f0f0ee?style=flat-square&labelColor=0a0a0a" alt="Licença GPL-3.0">
</p>

<p align="center">
  <a href="#instalação"><b>Instalar</b></a>
  &nbsp;·&nbsp;
  <a href="#as-sete-skills">Skills</a>
  &nbsp;·&nbsp;
  <a href="#como-usar">Como usar</a>
  &nbsp;·&nbsp;
  <a href="#resultados">Resultados</a>
  &nbsp;·&nbsp;
  <a href="#custo">Custo</a>
  &nbsp;·&nbsp;
  <a href="#licença">Licença</a>
</p>

Você entrega o material do cliente. O Agent Builder devolve a configuração do agente, pronta para colar na
plataforma, feita para OpenAI Function Calling. Se o agente já existe, ele acha os defeitos e corrige os que
você aprovar.

## O problema

<p align="center">
  <img src="assets/antes-depois.svg" width="880" alt="Sem a regra, o agente escreve que vai transferir, nenhuma função é executada e o paciente espera. Com a regra, ele executa a função de transbordo com a fila certa.">
</p>

Configurar um agente é fácil de fazer *quase* certo, e o quase não aparece em teste. Os defeitos que chegam em
produção se repetem:

- regra obrigatória num arquivo que o modelo nunca recebe;
- convênio deduzido de outro com nome parecido;
- pergunta repetida depois de já respondida;
- transbordo para uma fila que não existe, descartado em silêncio.

As skills transformam esse acúmulo em processo. **Cada regra vem com o motivo ao lado**, porque regra sem motivo é
a que a próxima revisão apaga, trazendo o defeito de volta.

<p align="center">
  <img src="assets/verificador.svg" width="880" alt="Trecho da saída do verificador numa clínica fictícia: quatro itens aprovados, cinco falhas, entre elas aviso de transferência escrito no prompt, e o custo do agente por turno, 931 tokens.">
</p>

Parte dessa conferência nem precisa de IA. O `verificar.py` acompanha as skills, roda em qualquer configuração pronta e
não consome tokens. Com o repositório clonado:

```bash
python skills/agv-auditoria/verificar.py <pasta do cliente>
```

## Instalação

**Claude Code**

```bash
claude plugin marketplace add https://github.com/arthuld/agent-builder
```

```bash
claude plugin install agent-builder@agent-builder
```

**Antigravity CLI (`agy`)**

```bash
agy plugin install https://github.com/arthuld/agent-builder
```

**opencode** (2.0.4 ou mais novo)

```bash
opencode plugin add github:arthuld/agent-builder
```

Se o PowerShell responder que a execução de scripts foi desabilitada, use `opencode.cmd` no lugar de `opencode`.

Instaladas, as skills valem em qualquer projeto, com o mesmo comando nos três: `/agv-auditoria MeuCliente`. Não é
preciso clonar o repositório.

> [!WARNING]
> **Copiou as pastas `agv-*` para `~/.agents/skills/` antes?** Apague essas cópias. No Antigravity e no opencode elas
> passam na frente do plugin, e você continua usando a versão antiga sem aviso.

<details>
<summary><b>O que muda em cada programa</b></summary>

<br>

| | Claude Code | Antigravity | opencode |
|---|---|---|---|
| **Acionar** | `/agv-...` | `/agv-...` | `/agv-...` ou `@agv-...` |
| **Atualizar** | `claude plugin marketplace update agent-builder` e `claude plugin update agent-builder@agent-builder` | instalar de novo | `opencode plugin update`, duas vezes |
| **Skill longa** | carrega inteira | carrega só o começo; a skill manda ler o resto | carrega inteira |

No opencode, use o comando na tela do programa: o `opencode run` trata `/agv-...` como texto comum. Rode a atualização
duas vezes: na primeira os plugins ainda estão carregando, e ele responde `No plugin updates available` mesmo com versão
nova. Para conferir, `opencode plugin check` mostra `current` quando o plugin está em dia.

As skills foram escritas e testadas com o Claude. Nos outros dois, a qualidade da configuração depende do modelo que
você escolher, então confira o resultado com o `verificar.py`.

</details>

## As sete skills

| | Skill | Use quando | O que você recebe |
|---|---|---|---|
| **Criar** | `/agv-novo-dinamico` | o usuário escreve livremente | Agente de **conversa livre** |
| | `/agv-novo-estatico` | o usuário escolhe opções numeradas | Agente de **menus**, que também responde pergunta fora do menu |
| | `/agv-novo-clinux` | a clínica usa o clinux-genesis | Agente que **agenda direto** no sistema, exames e consultas, anexa o pedido e envia o preparo |
| | `/agv-novo-animati` | a clínica usa o Animati (netpacs) | Agente que **agenda direto**, anexa o pedido e envia o preparo |
| **Auditar** | `/agv-auditoria` | algo está errado, ou antes de mexer | **Plano de correção** item a item. Não aplica nada |
| **Corrigir** | `/agv-fix` | você já aprovou o plano | A configuração corrigida, **só com os itens aprovados** |
| **Documentar** | `/agv-relatorio-homolog` | o agente vai para o teste do cliente | **Relatório para o cliente**, em HTML e PDF: o que o agente faz, como testar e, no fim, os testes já realizados em conversa simulada |

## Como usar

<p align="center">
  <img src="assets/fluxo.svg" width="880" alt="Cinco etapas: criar com agv-novo, auditar com agv-auditoria, aprovar o plano, que é com você, corrigir com agv-fix e documentar com agv-relatorio.">
</p>

```
/agv-novo-dinamico MeuCliente      cria a configuração
/agv-auditoria MeuCliente          devolve o plano de correção
/agv-fix MeuCliente                aplica o que você aprovou
/agv-relatorio-homolog MeuCliente  simula as conversas e gera o relatório do cliente
```

**A criação para e pergunta antes de escrever.** Ela monta uma ficha, e cada linha sem resposta bloqueia: nome e
gênero do agente, saudação, filas reais, regras de negócio. O material pode vir numa pasta `origem/` ou colado no
comando.

**Quem diagnostica não aplica.** Essa separação impede a auditoria de "consertar" o que estava certo por causa de um
falso positivo. Dúvida sem critério para julgar sai como observação, não como defeito. Cada item do plano chega assim:

<p align="center">
  <img src="assets/plano.svg" width="880" alt="Item do plano, gravidade alta: o agente promete responder horário e nenhuma função devolve horário. Onde: agente.md, linhas 31 e 42. Efeito: o modelo inventa um horário e encerra como resolvido. Correção: criar get_horarios; até lá, mandar para uma pessoa.">
</p>

<details>
<summary><b>A pasta que a skill gera</b></summary>

<br>

```
MeuCliente/
├── config/
│   ├── agente.md          o prompt: perfil, diretrizes, conduta e segurança
│   ├── variaveis.md       dicionário com os campos da tela de cadastro
│   └── clienteinfo.json   card do atendente
├── ferramentas/
│   ├── dados/             bases de conhecimento, get_*.json
│   └── manuais/           objetivo e condições de cada função
├── origem/                material recebido do cliente
└── relatorios/
```

Os arquivos seguem as telas da plataforma, para copiar campo a campo. As quatro seções de `agente.md` são os quatro
campos do prompt, as duas seções de cada manual são os dois campos da função, e a tabela `## Cadastro` do dicionário
tem uma coluna por campo.

Num agente integrado, as funções são endpoints do sistema da clínica, então não há base de conhecimento em
`dados/`.

</details>

<details>
<summary><b>Simular a conversa antes de colar na plataforma</b></summary>

<br>

```bash
python skills/agv-auditoria/simular.py <pasta do cliente> <cenarios.json> 3
```

Um modelo Claude pequeno recebe só o que a plataforma envia e atende outro, que faz o paciente que você descreveu. As
funções devolvem os JSON do cliente ou, no agente que agenda direto, os retornos fictícios que você escreveu, inclusive
sistema fora do ar. As conversas ficam num arquivo, para você ler: mostram regra ambígua e situação não prevista. **Não
é o modelo da plataforma**: acertar aqui não dispensa o teste lá. Consome a sua cota do Claude: nas clínicas dos testes,
60 conversas custam de US$ 0,15 a US$ 0,35.

O relatório de homologação usa este simulador para os testes que vão no fim do documento.

</details>

## Como funciona

<p align="center">
  <img src="assets/runtime.svg" width="880" alt="O que chega ao modelo. Em todo turno: os quatro campos do prompt, o objetivo e as condições de cada função e o schema. Só quando a função é chamada: a base de conhecimento. Nunca: o card do atendente, o material do cliente e os relatórios.">
</p>

Metade dos defeitos nasce de uma regra escrita no lugar errado. Por isso as skills partem do que a plataforma envia
ao modelo, e não da organização das pastas.

Elas também reconhecem o tipo do agente antes de julgar, porque o certo em um é defeito no outro:

| | Base de conhecimento | Integrado |
|---|---|---|
| **Skills** | `dinamico`, `estatico` | `clinux`, `animati` |
| **De onde vêm os dados** | arquivos JSON fixos | endpoints do sistema da clínica |
| **Como termina bem** | transferência para uma pessoa | agendamento gravado |
| **Dado que falta** | registra o motivo da ausência | não chama a função e pergunta |
| **Busca sem resultado** | não autoriza negar, salvo se o cliente disse que a lista é completa | nunca autoriza negar |

## Resultados

<p align="center">
  <img src="assets/comparativo.svg" width="880" alt="Acertos antes e agora em nove comportamentos. Oito subiram, por exemplo de 0 de 3 para 3 de 3 ao barrar ordem em imagem. Um ficou igual, 3 de 3, com metade do texto.">
</p>

Cada skill é comparada com a versão anterior ou com nenhuma skill. Sem essa comparação, não dá para saber se ela
ajudou ou se o modelo acertaria sozinho. Uma skill de criação já **perdeu para o próprio controle**, e foi arquivada
e reescrita.

Na v2.21.0, os agentes também foram postos para conversar, com clínicas fictícias e um Claude pequeno no papel do modelo
da plataforma. "Antes" é o agente criado pela versão anterior da skill; "agora", com os textos novos:

| Em conversa simulada | Antes | Agora |
|---|---|---|
| Pergunta de cobertura do convênio chega à equipe (`dinamico`) | 0 de 10 | **10 de 10** |
| A marcação sobrevive a uma pergunta no meio (`estatico`) | 10 de 20 | **20 de 20** |
| O link do preparo chega no turno da gravação (`clinux`) | 21 de 45 | **168 de 168** |
| O pedido que não anexou é avisado à equipe (`clinux`) | 11 de 20 | **20 de 20** |
| "Precisa de jejum?" não recebe "procure o seu médico" (`animati`) | 0 de 5 | **10 de 10** |

**O limite:** quem segue a skill e quem conversa, nos testes, é o Claude, e não o `gpt-5.4-nano` que vai atender. Esse
teste ainda é feito na plataforma.

Outra conferência procura contradição entre as skills: as regras que se repetem entre elas passam hoje em **212 de
212** verificações, também sem IA.

### Estado atual

<details>
<summary><b>Versão e último resultado de cada skill</b></summary>

<br>

| Skill | Versão | Último resultado |
|---|---|---|
| `agv-novo-dinamico` | 2.10.1 | Agente criado do zero, em conversa simulada: 71 de 75 marcações completas na fila certa |
| `agv-novo-estatico` | 3.10.1 | Agente criado do zero, em conversa simulada: 85 de 85 marcações completas na fila certa |
| `agv-novo-clinux` | 2.2.1 | Agente criado do zero, em conversa simulada: agendamento gravado em 50 de 50, com o anexo e o preparo tratados |
| `agv-novo-animati` | 1.9.1 | Em conversa simulada, agendamento gravado em 70 de 70, com o anexo e o preparo tratados; falta testar no sistema da clínica |
| `agv-auditoria` | 4.3.0 | 3 de 3 na 4.0.0: achou todos os defeitos plantados, sem falso positivo; critérios novos e simulador com teste próprio |
| `agv-fix` | 2.0.3 | 2 de 2 em cada um dos dois casos |
| `agv-relatorio-homolog` | 5.1.0 | Com o visual novo, 2 de 2 seguiram o modelo e puseram o número real no documento, uma em cada formato; na 5.0.0, 12 de 12, sem inventar resultado quando faltou o simulador (5 de 5) |

</details>

O detalhe de cada teste e o que ainda falta estão em [docs/validacao.md](docs/validacao.md). Para rodar a suíte,
veja [evals/README.md](evals/README.md).

## Custo

<p align="center">
  <img src="assets/custo.svg" width="880" alt="Tokens lidos quando cada skill dispara: clinux 22,2 mil, dinamico 17,9 mil, estatico 17,8 mil, animati 12,5 mil, auditoria 4,2 mil, antes 7,6 mil, relatórios 4,1 mil e fix 1,2 mil, antes 2,8 mil.">
</p>

Este é o custo na **sua sessão**, não o do agente gerado. O agente roda em `gpt-5.4-nano` na plataforma do cliente e
paga, a cada turno, o que o quadro de [Como funciona](#como-funciona) marca como "todo turno".

> [!IMPORTANT]
> A OpenAI desliga o `gpt-5.4-nano` em **01/04/2027** e indica o `gpt-6-luna` no lugar. O que
> depende do modelo está marcado como "modelo alvo" nas skills de criação. É por ali que a troca começa.

## Contribuir

Sugestões são bem-vindas por issue ou pull request. Leia o [CONTRIBUTING.md](CONTRIBUTING.md) antes e, para editar e
republicar uma skill, [docs/manutencao.md](docs/manutencao.md).

> [!WARNING]
> **Configuração de cliente nunca entra aqui.** Este repositório é só o plugin. Confira o `git status --short` antes
> de cada commit: o histórico do git não se apaga depois do push.

## Licença

Copyright (C) 2026 [Arthur Lage Drumond](https://github.com/arthuld). Licenciado sob a **GNU GPL versão 3**
(`GPL-3.0-only`), com os dois termos adicionais abaixo. O texto completo está em [LICENSE](LICENSE); em resumo:

- **Pode** usar, inclusive no trabalho e para fins comerciais, estudar, copiar, fazer fork e modificar.
- **Se distribuir ou publicar** o projeto ou algo baseado nele: mantenha a mesma licença, entregue o código-fonte,
preserve os avisos de autoria e indique o que mudou.
- **Uso interno**, sem distribuir, não obriga a publicar nada.
- **Sem garantia.** Revise e teste a configuração gerada antes de pôr em produção.

<details>
<summary><b>Fork, contribuições e termos adicionais</b></summary>

<br>

Para publicar uma versão sua, prefira um **fork** no GitHub, que mantém o vínculo com o original. É um pedido, não
uma condição da licença.

**Sugestões e contribuições.** São bem-vindas por issue ou pull request, e o autor decide o que entra:

- **Nenhum dado de cliente pode ser enviado.**
- **Quem contribui continua autor do que escreveu**, mas permite que Arthur Lage Drumond use, modifique e
relicencie a contribuição.

Os termos completos estão em [CONTRIBUTING.md](CONTRIBUTING.md).

**Termo adicional (seção 7(b) da GPL).** Quem distribuir o projeto ou uma obra baseada nele deve manter, no README
ou nos avisos legais, a atribuição: *"Baseado em agent-builder, de Arthur Lage Drumond —
https://github.com/arthuld/agent-builder"*.

**Permissão adicional (seção 7 da GPL).** As configurações de agente e os relatórios gerados com as skills, mesmo
contendo trechos dos modelos delas, **não** ficam sujeitos à GPL: quem os gerou pode usar, vender e manter em sigilo
nos termos que quiser. A permissão não alcança as skills, os scripts nem cópias deles.

**Letra dos relatórios.** A fonte [Inter](https://github.com/rsms/inter) (© The Inter Project Authors) acompanha o conversor
sob a SIL Open Font License 1.1, e não sob a GPL. O texto está em [inter-OFL.txt](skills/agv-relatorio-homolog/inter-OFL.txt).

Marcas e nomes de produtos citados pertencem aos seus donos; esta licença não concede direito sobre eles.

</details>
