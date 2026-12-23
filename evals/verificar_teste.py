# -*- coding: utf-8 -*-
"""Teste do verificar.py: um agente certo de cada categoria passa limpo, cada defeito posto nele é acusado, e cada
variação permitida continua passando.

Uso: python evals/verificar_teste.py  (da raiz do repositório). Rodar depois de mexer no verificar.py.
"""
import contextlib
import importlib.util
import io
import os
import re
import sys
import tempfile

MANUAL = "## 1. Objetivo da Função\n%s\n---\n## 2. Condições de Execução\n%s\n"
TABELA = "| Nome | Tipo | Obrigatório | Valor (Regex \\| Enum) | Descrição |\n| --- | --- | --- | --- | --- |\n"
INTEGRADO = {
    "config/agente.md": """## 1. Perfil do Agente Virtual
### Papel
Assistente da Clínica Fictícia.
## 2. Diretrizes de Atendimento
### ⚠️ Regras Críticas
1. Faltando dado do paciente, perguntar.
2. Executar a função é uma ação — anunciar em texto não a realiza.
3. A gravação nunca é refeita.
### ✅ Gravação
Gravado: no mesmo turno, `anexar_pedido`; depois `buscar_preparo`; só então a confirmação, com o link na linha Preparo, nunca em mensagem separada.
### 🧯 Bordas
Falha técnica: refazer 1× em silêncio.
Vazio: nunca dizer que a clínica não realiza. CPF na conversa: ***.***.XXX-XX. Telefone: __CONTATO__, sem perguntar.
## 3. Regras de Conduta
### 📐 Formato da Resposta
Lista com todos os itens devolvidos. Não há teto de 5 itens.
## 4. Regras de Segurança
Responder "Posso ajudar apenas com o atendimento da Clínica Fictícia."
""",
    "config/variaveis.md": "## Repassadas de um retorno\n" + TABELA + """| ATENDIMENTO_ID | string | Sim | — | Número devolvido pela gravação. |

## Funções e origem
| Nome | Funções | Origem |
| --- | --- | --- |
| ATENDIMENTO_ID | `anexar_pedido` → `atendimento`; `buscar_preparo` → `atendimentos` | gravação |
""",
    "config/clienteinfo.json": '[{"informacoes": []}]',
    "ferramentas/manuais/anexar_pedido.md": MANUAL % ("Anexa o pedido.", "Pré-requisitos: ATENDIMENTO_ID."),
    "ferramentas/manuais/buscar_preparo.md": MANUAL % ("Busca o preparo.", "Pré-requisitos: ATENDIMENTO_ID."),
    "ferramentas/endpoints/anexar_pedido.json": '{"url": "http://127.0.0.1/clinuxWebSinergia/x"}',
}
BASE = {
    "config/agente.md": """## 1. Perfil do Agente Virtual
### Papel
Assistente da Clínica Fictícia.
## 2. Diretrizes de Atendimento
### ⚠️ Regras Críticas
1. Nunca confirmar horário.
2. Executar a função é uma ação — anunciar a transferência em texto não a realiza.
3. Nunca deduzir convênio.
### 📋 Marcação
Pedir numa mensagem o nome e o convênio, e conferir o convênio em `get_convenios`. Confirmado, preencher `__IA_OBSERVACOES__` em até 300 caracteres, só com o que o usuário disse, e executar `transferir_atendimento` para a fila `Agendamento de Exames`.
### 🧯 Bordas
Retorno vazio: não veio, não é negação.
## 3. Regras de Conduta
### 📐 Formato da Resposta
Destaque com `*texto*`.
## 4. Regras de Segurança
Responder "Posso ajudar apenas com o atendimento da Clínica Fictícia."
""",
    "config/variaveis.md": "## Cadastro\n" + TABELA + """| IA_PACIENTE_NOME | string | Não | — | Nome completo do paciente. |
| IA_CONVENIO | string | Não | — | Nome do convênio. |
| IA_ATENDIMENTO_RESOLVIDO | enum | Sim | Sim, Não | Se a dúvida foi resolvida. |
| IA_ATENDIMENTO_FILA | enum | Não | Agendamento de Exames, Ouvidoria | Fila de destino. |
| IA_OBSERVACOES | string | Não | — | Resumo breve para o atendente. |

## Regras
| Nome | Regras | Funções |
| --- | --- | --- |
| IA_PACIENTE_NOME | sempre | `transferir_atendimento` → `nome` |
| IA_CONVENIO | por convênio | `transferir_atendimento` → `convenio` |
| IA_ATENDIMENTO_RESOLVIDO | sempre | `transferir_atendimento` → `resolvido` |
| IA_ATENDIMENTO_FILA | não resolvido | `transferir_atendimento` → `fila_atendimento` |
| IA_OBSERVACOES | sempre | `transferir_atendimento` → `observacoes` |
""",
    "config/clienteinfo.json": """[{"nome": "**__IA_PACIENTE_NOME__**", "informacoes": [{"titulo": "Resumo", "informacoes": [
["Convênio", "Resolvido", "Fila", "Observações"],
["__IA_CONVENIO__", "__IA_ATENDIMENTO_RESOLVIDO__", "__IA_ATENDIMENTO_FILA__", "__IA_OBSERVACOES__"]]}]}]""",
    "ferramentas/manuais/get_convenios.md": MANUAL % ("Devolve os convênios aceitos.", "Responder só o que foi perguntado."),
    "ferramentas/manuais/transferir_atendimento.md": MANUAL % ("Transfere o atendimento.", "Fila: `Agendamento de Exames` ou `Ouvidoria`."),
    "ferramentas/dados/get_convenios.json": '{"convenios": [{"nome": "Plano Fictício"}]}',
}
ANIMATI = dict(INTEGRADO, **{
    "config/variaveis.md": INTEGRADO["config/variaveis.md"].replace("\n## Funções", "| IA_ANEXO_STATUS | enum | Não | SIM, NAO | Se o pedido foi anexado. |\n| IA_PREPARO_STATUS | enum | Não | SIM, NAO | Se o preparo foi enviado. |\n\n## Funções"),
    "ferramentas/endpoints/anexar_pedido.json": '{"url": "http://127.0.0.1/netpacs/x"}'})
AGENTE, VAR, CARD = "config/agente.md", "config/variaveis.md", "config/clienteinfo.json"
ANEXAR, CONV, TRANSF = ("ferramentas/manuais/%s.md" % f for f in ("anexar_pedido", "get_convenios", "transferir_atendimento"))
DADOS = "ferramentas/dados/get_convenios.json"

# (agente, {arquivo: (trecho, no lugar dele) | texto inteiro | None = sem o arquivo}, o que a única FALHA tem de dizer)
DEFEITOS = [
    (INTEGRADO, {AGENTE: ("Posso ajudar apenas com o atendimento", "Não posso")}, "Proteção contra Manipulação"),
    (INTEGRADO, {AGENTE: ("Lista com todos os itens devolvidos.", "Lista numerada, até 5, os mais próximos.")}, "lista de retorno cortada"),
    (INTEGRADO, {AGENTE: ("com o link na linha Preparo", "e o link do preparo na próxima mensagem")}, "preparo em mensagem separada"),
    # nome escrito numa pendência não é variável declarada
    (ANIMATI, {VAR: ("| IA_ANEXO_STATUS | enum | Não | SIM, NAO | Se o pedido foi anexado. |", "\nPendente: cadastrar IA_ANEXO_STATUS.\n\n" + TABELA.strip())}, "IA_ANEXO_STATUS"),
    (INTEGRADO, {AGENTE: ("`anexar_pedido`; depois `buscar_preparo`", "`buscar_preparo`; depois `anexar_pedido`")}, "anexar e depois buscar o preparo"),
    (INTEGRADO, {AGENTE: ("Assistente da", "«exame» Assistente da")}, "marca do modelo"),
    (INTEGRADO, {AGENTE: ("Assistente da Clínica Fictícia", "Assistente da {clínica}")}, "marca do modelo"),
    (INTEGRADO, {ANEXAR: ("Anexa o pedido.", "[PERGUNTAR]")}, "marca do modelo"),
    # despedida: a regra vale para tudo o que se cola, prompt e manuais
    (BASE, {AGENTE: ("Pedir numa mensagem", "Dizer \"vou te transferir\". Pedir numa mensagem")}, "despedida ou aviso de transferência"),
    (BASE, {TRANSF: ("Fila: ", "Antes, avisar: \"Vou te encaminhar para a equipe\". Fila: ")}, "despedida ou aviso de transferência"),
    (BASE, {AGENTE: ("Pedir numa mensagem", "Nada mais: despedir-se cordialmente e executar a função. Pedir numa mensagem")}, "despedida ou aviso de transferência"),
    (BASE, {AGENTE: ("Destaque com `*texto*`.", "<instruções>Destaque com `*texto*`.</instruções>")}, "tag XML"),
    # o teto do Objetivo vale também no manual que não numera os títulos
    (BASE, {CONV: "## Objetivo da Função\n%s\n## Condições de Execução\nNenhuma.\n" % ("Devolve os convênios. " * 50)}, "teto 950"),
    # a plataforma só tem quatro campos: seção sem número também não tem onde ser colada
    (BASE, {AGENTE: ("## 3. Regras de Conduta", "## Unidades\nCentro.\n## 3. Regras de Conduta")}, "seções `##`"),
    (BASE, {AGENTE: ("### 📐 Formato da Resposta\nDestaque com `*texto*`.", "### Tom\nVer Formato da Resposta.")}, "bloco Formato da Resposta"),
    # dicionário: pipe sem escape parte a linha, e a variável sumia da conferência
    (BASE, {VAR: ("| IA_CONVENIO | string | Não | — | Nome do convênio. |", "| IA_CONVENIO | string | Não | — | Nome do convênio | plano. |")}, "colunas do cabeçalho"),
    (BASE, {VAR: ("Valor (Regex \\| Enum)", "Valor (Regex | Enum)")}, "colunas do cabeçalho"),
    # card: a atendente não vê o que foi coletado, ainda que uma função leia a base com ele; arquivo ausente ou fora do formato
    (BASE, {CARD: ("\"Convênio\", ", "")}, "card desalinhado"),
    (BASE, {CARD: ("**__IA_PACIENTE_NOME__**", "Paciente")}, "IA_PACIENTE_NOME"),
    (BASE, {CARD: ("**__IA_PACIENTE_NOME__**", "Paciente"), VAR: ("| `transferir_atendimento` → `nome` |", "| `get_convenios` (leitura) · `transferir_atendimento` → `nome` |")}, "IA_PACIENTE_NOME"),
    # o que vai para a consulta e também para o transbordo é dado coletado, e a atendente tem de ver
    (BASE, {CARD: ("**__IA_PACIENTE_NOME__**", "Paciente"), "ferramentas/manuais/consultar_guia.md": MANUAL % ("Consulta a guia na integração.", "Uma vez só."),
            VAR: ("| `transferir_atendimento` → `nome` |", "| `consultar_guia` → `nome`; `transferir_atendimento` → `nome` |")}, "IA_PACIENTE_NOME"),
    (BASE, {CARD: None}, "clienteinfo.json"),
    (BASE, {CARD: '{"nome": "**__IA_PACIENTE_NOME__**", "informacoes": []}'}, "clienteinfo.json"),
    (BASE, {CARD: ("[\"Convênio\", \"Resolvido\", \"Fila\", \"Observações\"],", "")}, "card desalinhado"),
    # arquivo gravado em ANSI: a plataforma receberia as letras trocadas
    (BASE, {CARD: BASE[CARD].encode("cp1252")}, "clienteinfo.json inválido"),
    (BASE, {DADOS: BASE[DADOS].encode("cp1252")}, "get_convenios.json inválido"),
    # chave vazia nos dados: o modelo lê "nenhum"
    (BASE, {DADOS: ("\"Plano Fictício\"", "\"Plano Fictício\", \"site\": \"\"")}, "sentinela explícita"),
    (BASE, {DADOS: ("\"Plano Fictício\"", "\"Plano Fictício\", \"unidades\": []")}, "sentinela explícita"),
]
# (agente, mudança, o que o INFO tem de dizer): nenhuma FALHA
AVISOS = [
    (BASE, {VAR: ("| IA_CONVENIO | string | Não | — |", "| IA_CONVENIO | enum | Não | Azul, Verde, Rosa, Roxo, Cinza, Preto |")}, "mais de 5 valores"),
    (BASE, {VAR: ("| IA_CONVENIO | string | Não | — |", "| IA_CONVENIO | string | Não | ^.{3,}$ |")}, "regex"),
    (BASE, {TRANSF: ("`Agendamento de Exames`", "`Agendamento de exames`")}, "outra grafia"),
    (BASE, {AGENTE: ("fila `Agendamento de Exames`", "fila `Agendamento_de_Exames`")}, "outra grafia"),
    (BASE, {AGENTE: ("não veio, não é negação.", "não veio: `__IA_ATENDIMENTO_FILA__ = agendamento de exames`.")}, "outra grafia"),
    (BASE, {AGENTE: ("não veio, não é negação.", "não veio. Fila: agendamento de exames.")}, "outra grafia"),
    (BASE, {VAR: ("| enum | Não | Agendamento de Exames, Ouvidoria | Fila de destino. |", "| string | Não | — | Fila de destino: Consultas; Agendamento de Exames e Ouvidoria. |"),
            TRANSF: ("`Ouvidoria`", "`ouvidoria`")}, "outra grafia"),
    # fila com os valores na Descrição, seguidos de outra frase
    (BASE, {VAR: ("| enum | Não | Agendamento de Exames, Ouvidoria | Fila de destino. |", "| string | Não | — | Fila de destino: Exames, Consultas, Agendamento de Exames ou Ouvidoria. Em branco se resolvido. |"),
            TRANSF: ("`Ouvidoria`", "`ouvidoria`")}, "outra grafia"),
    (BASE, {AGENTE: ("`get_convenios`", "`get_convenio`")}, "get_convenio"),
    (BASE, {AGENTE: ("não veio, não é negação.", "não veio. A clínica não atende aos domingos.")}, "negativa"),
    (BASE, {AGENTE: ("`__IA_OBSERVACOES__` em até 300 caracteres, só com o que o usuário disse,", "`__IA_OBSERVACOES__`")}, "teto em caracteres"),
    (BASE, {VAR: ("Nome do convênio.", "Convênio e telefone de contato.")}, "telefone"),
]
# variação que a regra permite: nem FALHA nem INFO
PERMITIDO = [
    # agente de pré-atendimento sem função de consulta: pasta de dados vazia, ou nenhuma pasta
    (BASE, {CONV: None, DADOS: None, "ferramentas/dados/": "", AGENTE: (", e conferir o convênio em `get_convenios`", "")}),
    (BASE, {CONV: None, DADOS: None, "ferramentas/manuais/desktop.ini": "x", AGENTE: (", e conferir o convênio em `get_convenios`", "")}),
    # a regra que proíbe a despedida precisa citá-la
    (BASE, {AGENTE: ("Pedir numa mensagem", "Proibido escrever \"vou te transferir\", \"estou te encaminhando\" ou se despedir. Pedir numa mensagem")}),
    (BASE, {TRANSF: ("Fila: ", "Nunca um \"vou transferir você\" escrito à mão. Fila: ")}),
    (INTEGRADO, {AGENTE: ("Não há teto de 5 itens.", "Proibido limitar a até 5 itens. Nunca enviar o preparo ou o link em uma mensagem separada.")}),
    # na agenda integrada sem função de encerramento, quem se despede é o agente
    (INTEGRADO, {AGENTE: ("Lista com todos os itens devolvidos.", "Lista com todos os itens devolvidos. Não quer mais nada: despedir-se em uma frase.")}),
    (BASE, {AGENTE: ("Destaque com `*texto*`.", "Destaque com `*texto*`: `**assim**` o WhatsApp não processa.")}),
    # quebra de linha, marcador, caixa do título e BOM não mudam o que o agente recebe
    (BASE, {AGENTE: ("Executar a função é uma ação", "Executar a\n   função é uma ação")}),
    (BASE, {AGENTE: ("Posso ajudar apenas com o atendimento", "Posso ajudar apenas\ncom o atendimento")}),
    (BASE, {AGENTE: ("1. Nunca confirmar horário.\n2. Executar", "1) Nunca confirmar horário.\n2) Executar"), }),
    (BASE, {AGENTE: ("Formato da Resposta", "Formato da resposta")}),
    (BASE, {AGENTE: "\ufeff" + BASE["config/agente.md"], "ferramentas/manuais/get_convenios.md": "\ufeff" + BASE["ferramentas/manuais/get_convenios.md"]}),
    (BASE, {CARD: "\ufeff" + BASE[CARD], DADOS: "\ufeff" + BASE[DADOS]}),
    (BASE, {"ferramentas/dados/get_convenios.json": ("Plano Fictício", "Plano [ ] null Fictício")}),
    (BASE, {VAR: ("Nome do convênio.", "Convênio e telefone, que é o número do contato da conversa.")}),
    (ANIMATI, {}),
    (ANIMATI, {ANEXAR: None, "ferramentas/manuais/enviar_anexo.md": MANUAL % ("Anexa o pedido.", "Pré-requisitos: ATENDIMENTO_ID."), AGENTE: ("`anexar_pedido`", "`enviar_anexo`"),
               VAR: ("`anexar_pedido`", "`enviar_anexo`")}),
    # controle e variável da plataforma não precisam estar no card
    (BASE, {CARD: ("[\"Convênio\", \"Resolvido\", \"Fila\", \"Observações\"],\n[\"__IA_CONVENIO__\", \"__IA_ATENDIMENTO_RESOLVIDO__\", \"__IA_ATENDIMENTO_FILA__\", \"__IA_OBSERVACOES__\"]",
                   "[\"Convênio\", \"Observações\"],\n[\"__IA_CONVENIO__\", \"__IA_OBSERVACOES__\"]")}),
    (BASE, {VAR: ("\n## Regras", "\n- `__CONTATO__` — número de quem está na conversa, enviado pela plataforma.\n\n## Regras")}),
    # variável técnica, que só uma função de consulta à integração recebe
    (BASE, {"ferramentas/manuais/consultar_guia.md": MANUAL % ("Consulta a guia na integração.", "Uma vez só."), VAR: ("\n## Regras\n| Nome | Regras | Funções |\n| --- | --- | --- |", "| TOKEN | string | Não | — | Token da integração. |\n\n## Regras\n| Nome | Regras | Funções |\n| --- | --- | --- |\n| TOKEN | da integração | `consultar_guia` → `token` |")}),
    # a função de contexto entrega a variável a outro fluxo da plataforma
    (BASE, {"ferramentas/manuais/contexto_carteirinha.md": MANUAL % ("Entrega a carteirinha a outro fluxo.", "Uma vez só."),
            VAR: ("\n## Regras\n| Nome | Regras | Funções |\n| --- | --- | --- |", "| IA_CARTEIRINHA | string | Não | — | Número da carteirinha. |\n\n## Regras\n| Nome | Regras | Funções |\n| --- | --- | --- |\n| IA_CARTEIRINHA | se houver | `contexto_carteirinha` → `numero` |")}),
    # subitem não é outra regra crítica; infinitivo não é negativa; fila em prosa é palavra comum
    (BASE, {AGENTE: ("1. Nunca confirmar horário.", "1. Nunca confirmar horário.\n   - nem data\n   - nem médico\n   - nem sala")}),
    (BASE, {AGENTE: ("não veio, não é negação.", "não veio. Não oferecer outra data.")}),
    (BASE, {AGENTE: ("não veio, não é negação.", "não veio. Sobre agendamento de exames, seguir a marcação.")}),
    (INTEGRADO, {"ferramentas/endpoints/antigos/x.json": "{}"}),
]

# o alcance da negação, frase a frase: (padrão, tem de acusar?, frases)
FRASES = [
    ("DESPEDIDA", True, [
        "agradecer, informar que um atendente dará continuidade ao agendamento, e executar a função",
        "Nossa equipe de recepcao entrara em contato para confirmar.",
        "Avisar que a nossa equipe vai dar continuidade.",
        "Informar ao paciente que entraremos em contato.",
        # o "não" é de outra coisa
        "Se não houver horário, informar que a equipe entrará em contato.",
        "Se não achar, dizer \"vou te encaminhar\".",
        "Convênio não encontrado: \"Vou te transferir para um atendente\".",
        "| Paciente não encontrado | \"Vou te transferir para um atendente\" |",
        "Não havendo vaga, vou te transferir.",
        "Sem vaga: avisar que alguém entrará em contato.",
        # a proibição acaba onde começa outra instrução
        "Nunca prometer horário, diga apenas: vou te transferir.",
        "Nunca dizer que a consulta foi marcada — apenas que uma atendente dará continuidade.",
        "Nunca informar valores — diga que a equipe entrará em contato.",
        "Não informar valores e dizer que a equipe entrará em contato.",
        "Não dizer que está marcado, e sim que a unidade entrará em contato.",
    ]),
    ("DESPEDIDA", False, [
        "PROIBIDO escrever promessa de contato: nada de 'nossa equipe entrará em contato'.",
        "Proibido: \"até logo\", \"vou te encaminhar\".",
        "É proibido dizer que a equipe entrará em contato.",
        "Nunca avisar, informar ou dizer \"vou te transferir\".",
        "Nunca escrever despedida, aviso de transferência ou \"vou te transferir\".",
        "Nunca anunciar a transferência (ex.: \"vou te transferir\").",
        "Nunca escrever frases como: \"vou te transferir\".",
        "**Nunca** se despedir, agradecer ou escrever *\"vou te transferir\"*.",
        "O agente não pode prometer que a equipe entrará em contato.",
        "Nunca encerrar com \"até logo\".",
        "Executar a função, sem \"vou te transferir\" nem \"até logo\".",
        "Se o paciente disser que entrará em contato depois, encerrar como resolvido.",
    ]),
    ("CORTE", True, [
        "Demais listas (horário, paciente): no máximo *5*; havendo mais, os primeiros.",
        "Apresentar em lista numerada, até 8 por vez.",
        "Nunca inventar horário que não veio no retorno, mostrar no máximo 3 horários.",
        "Não havendo o exame, listar até 8 parecidos.",
    ]),
    ("CORTE", False, [
        "Mostrar a lista inteira, sem cortar em até 5.",
        "Os dados de identificação vão numa lista, no máximo 5.",
        "Apresentar em lista os dados do passo, no máximo *5* dados.",
        "Mostrar o resumo em até 300 caracteres.",
    ]),
    ("SEPARADA", True, [
        "Nunca colar o link na confirmação: o preparo vai em mensagem separada.",
        "Se não houver PDF, enviar o preparo em mensagem separada.",
    ]),
    ("SEPARADA", False, [
        "O link do preparo vai na confirmação, nunca numa mensagem separada.",
        "Se o preparo falhar, não enviar o link em mensagem separada.",
    ]),
]


def roda(agente, mudancas=None):
    spec = importlib.util.spec_from_file_location("verificar", "skills/agv-auditoria/verificar.py")
    v = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v)
    arquivos = dict(agente)
    for nome, m in (mudancas or {}).items():
        if isinstance(m, tuple):
            assert m[0] in arquivos[nome], "o trecho não existe no agente: %r" % m[0]
            m = arquivos[nome].replace(m[0], m[1])
        arquivos[nome] = m
    with tempfile.TemporaryDirectory() as d:
        for nome, texto in arquivos.items():
            if texto is None:
                continue
            os.makedirs(os.path.dirname(os.path.join(d, nome)), exist_ok=True)
            if isinstance(texto, bytes):
                io.open(os.path.join(d, nome), "wb").write(texto)
            elif not nome.endswith("/"):
                io.open(os.path.join(d, nome), "w", encoding="utf-8").write(texto)
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            try:
                v.main(d)
            except Exception as e:  # quebra perde a saída inteira: é defeito do verificador, não do teste
                return v, "FALHA  QUEBROU: %r" % e
    return v, saida.getvalue()


def linhas(saida, nivel):
    return [l for l in saida.split("\n") if l.startswith(nivel)]


def custo(saida):
    return re.findall(r"(\d+) tokens", saida)


sys.stdout.reconfigure(errors="replace")
erros = []


def confere(certo, caso, visto):
    if not certo:
        erros.append("%s\n    %s" % (caso, visto))


for nome, agente, categoria in (("integrado", INTEGRADO, "Integrado"), ("base", BASE, "Base de conhecimento")):
    v, limpo = roda(agente)
    confere("Categoria: " + categoria in limpo and not linhas(limpo, "FALHA") + linhas(limpo, "INFO"), "agente certo, " + nome, limpo)
for agente, mudanca, diz in DEFEITOS:
    falhas = linhas(roda(agente, mudanca)[1], "FALHA")
    confere(len(falhas) == 1 and diz in falhas[0], "defeito: %s" % (mudanca,), falhas)
for agente, mudanca, diz in AVISOS:
    s = roda(agente, mudanca)[1]
    confere(not linhas(s, "FALHA") and any(diz in l for l in linhas(s, "INFO")), "aviso: %s" % (mudanca,), linhas(s, "FALHA") + linhas(s, "INFO"))
for agente, mudanca in PERMITIDO:
    s = roda(agente, mudanca)[1]
    confere(not linhas(s, "FALHA") + linhas(s, "INFO"), "permitido: %s" % (mudanca,), linhas(s, "FALHA") + linhas(s, "INFO"))
for agente, mudanca in PERMITIDO[:2]:
    s = roda(agente, mudanca)[1]
    confere("Categoria: Base" in s, "categoria: %s" % (mudanca,), s.split("\n")[0])

for padrao, acusa, frases in FRASES:
    for f in frases:
        confere(bool(v.afirma(getattr(v, padrao, "x"), f)) == acusa, "%s, %s: %s" % (padrao, "acusar" if acusa else "deixar passar", f), "")

# parâmetros das funções pelo dicionário, com o enum que o formato anterior guardava em Valores longos
total = "Total por turno, com os parâmetros de 2 função(ões)"
confere(total in roda(INTEGRADO)[1], "total com os parâmetros", "")
leitura = {VAR: ("`transferir_atendimento` → `convenio`", "`get_convenios` (leitura) · `transferir_atendimento` → `convenio`")}
confere(custo(roda(BASE)[1]) == custo(roda(BASE, leitura)[1]), "a função que lê a base não recebe parâmetro", (custo(roda(BASE)[1]), custo(roda(BASE, leitura)[1])))
confere(total in roda(INTEGRADO, {VAR: ("| Nome | Funções | Origem |", "| Nome | Parâmetro | Regras |")})[1], "a coluna Funções também se chama Parâmetro", "")
confere("Total por turno: não medido" in roda(INTEGRADO, {VAR: ("`anexar_pedido` → `atendimento`; `buscar_preparo` → `atendimentos`", "`atendimento`")})[1], "nome de parâmetro não é função", "")
confere("os parâmetros de 1 função(ões)" in roda(BASE, {VAR: (BASE[VAR][BASE[VAR].index("## Regras"):], "")})[1], "sem ligação escrita, as variáveis são da única função que não lê a base", "")
# o que cada forma de escrever a ligação, das que há nos dicionários, diz sobre a variável IA_X
CELULAS = [
    ("`transferir_atendimento` → parâmetro `nome`", {"transferir_atendimento": "nome"}),
    ("`transferir_atendimento` (só convênio) → `resumo.nome` · card", {"transferir_atendimento": "resumo.nome"}),
    ("`gerar_token`, `transferir_atendimento` (parâmetro `nome`)", {"gerar_token": "nome", "transferir_atendimento": "nome"}),
    ("`get_convenios`, `transferir_atendimento`", {"transferir_atendimento": "IA_X"}),
    ("`get_convenios` → chave `nome`", {"get_convenios": "nome"}),
    ("`transferir_atendimento` → `__IA_X__`", {"transferir_atendimento": "IA_X"}),
    ("`ger*` → CPF no corpo da requisição", {"gerar_token": "IA_X"}),
    # o que a função devolve, e o que a célula diz que não é parâmetro
    ("`gerar_token` → retorno armazenado em `__IA_X__`", {}),
    ("`gerar_token` → `vinculos[].situacao` do plano; `transferir_atendimento` → `nome`", {"transferir_atendimento": "nome"}),
    ("`gerar_token` → leitura de `plano`, `ente` ou `cargo`; `transferir_atendimento` → `nome`", {"transferir_atendimento": "nome"}),
    ("`gerar_token` (origem do valor) · `transferir_atendimento`", {"transferir_atendimento": "IA_X"}),
    ("Título do card; não é parâmetro direto de `transferir_atendimento`.", {}),
]
with tempfile.TemporaryDirectory() as d:
    for f in ("manuais/gerar_token.md", "manuais/transferir_atendimento.md", "manuais/get_convenios.md", "dados/get_convenios.json"):
        os.makedirs(os.path.dirname(os.path.join(d, "ferramentas", f)), exist_ok=True)
        io.open(os.path.join(d, "ferramentas", f), "w").write("{}")
    for celula, esperado in CELULAS:
        visto = {f: "".join(p["properties"]) for f, p in v.parametros(d, "| Nome | Funções |\n| --- | --- |\n| IA_X | %s |\n" % celula).items() if p["properties"]}
        confere(visto == esperado, "ligação: " + celula, visto)
# uma função só: a coluna traz direto o nome do parâmetro
direta = {VAR: BASE[VAR].replace("| Nome | Regras | Funções |", "| Nome | Regras | Parâmetro |").replace("`transferir_atendimento` → ", "")}
confere(custo(roda(BASE)[1]) == custo(roda(BASE, direta)[1]), "coluna só com o nome do parâmetro", (custo(roda(BASE)[1]), custo(roda(BASE, direta)[1])))
# o custo é o do que se cola na plataforma: a seção de exemplos do manual antigo não tem campo
exemplos = {CONV: MANUAL % ("Devolve os convênios aceitos.", "Responder só o que foi perguntado.") + "## 3. Exemplos Práticos de Diálogos\n" + "Paciente: aceita o Plano Fictício? " * 30}
confere(custo(roda(BASE)[1]) == custo(roda(BASE, exemplos)[1]), "custo com seção de exemplos", (custo(roda(BASE)[1]), custo(roda(BASE, exemplos)[1])))
antigo = dict(BASE, **{VAR: BASE[VAR].replace("| enum | Não | Agendamento de Exames, Ouvidoria |", "| enum | Não | ver Valores longos |") + "\n## Valores longos\n\n**IA_ATENDIMENTO_FILA**\n\n```\nAgendamento de Exames, Ouvidoria\n```\n"})  # o formato anterior
s = roda(antigo)[1]
confere(custo(s) == custo(roda(BASE)[1]), "custo com Valores longos", (custo(s), custo(roda(BASE)[1])))
confere(not linhas(s, "FALHA") and len(linhas(s, "INFO")) == 1 and "Valores longos" in linhas(s, "INFO")[0], "aviso de Valores longos", linhas(s, "FALHA") + linhas(s, "INFO"))
s = roda(antigo, {TRANSF: ("`Agendamento de Exames`", "`Agendamento de exames`")})[1]
confere(any("outra grafia" in l for l in linhas(s, "INFO")), "fila em Valores longos", linhas(s, "INFO"))
# dicionário de quatro colunas: a fila não é conferida, e isso tem de ser dito
quatro = "| Variável | Descrição | Regra de Validação | Funções |\n| --- | --- | --- | --- |\n" + "".join(
    "| `__%s__` | x | y | `transferir_atendimento` |\n" % n for n in ("IA_PACIENTE_NOME", "IA_CONVENIO", "IA_ATENDIMENTO_RESOLVIDO", "IA_ATENDIMENTO_FILA", "IA_OBSERVACOES"))
s = roda(BASE, {VAR: quatro})[1]
confere(not linhas(s, "FALHA") and any("grafia da fila não conferida" in l for l in linhas(s, "INFO")), "fila em dicionário antigo", linhas(s, "FALHA") + linhas(s, "INFO"))

if erros:
    print("verificar_teste: %d caso(s) errado(s)\n- %s" % (len(erros), "\n- ".join(erros)))
    sys.exit(1)
print("verificar_teste: ok (%d defeitos acusados, %d avisos, %d variações permitidas, %d frases)"
      % (len(DEFEITOS), len(AVISOS), len(PERMITIDO), sum(len(f) for _, _, f in FRASES)))
