# -*- coding: utf-8 -*-
"""Teste do simular.py sem gastar modelo: as falas vêm de um modelo de mentira.

Uso: python evals/simular_teste.py  (da raiz do repositório). Rodar depois de mexer no simular.py.
"""
import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile

SKILL = os.path.abspath("skills/agv-auditoria")
sys.path.insert(0, SKILL)
spec = importlib.util.spec_from_file_location("simular", os.path.join(SKILL, "simular.py"))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)

CADASTRO = "| Nome | Tipo | Obrigatório | Valor (Regex \\| Enum) | Descrição |\n| --- | --- | --- | --- | --- |\n"
MANUAL = "## 1. Objetivo da Função\n%s\n---\n## 2. Condições de Execução\nNenhuma.\n"
BASE = {
    "config/agente.md": "# Título\n## 1. Perfil do Agente Virtual\nAgente da Clínica Fictícia. Telefone: __CONTATO__.\n",
    "config/variaveis.md": "## Cadastro\n" + CADASTRO
    + "| IA_RESOLVIDO | enum | Sim | SIM, NAO | Se resolveu com __CONTATO__. |\n| IA_FILA | enum | Não | Exames, Central | Fila. |\n"
    + "## Regras\n| Nome | Regras | Funções |\n| --- | --- | --- |\n"
    + "| IA_RESOLVIDO | x | `transferir_atendimento` → `resolvido` |\n| IA_FILA | x | `get_exames` (leitura) · `transferir_atendimento` → `fila` |\n",
    "ferramentas/manuais/get_exames.md": MANUAL % "Lista os exames. Telefone: __CONTATO__.",
    "ferramentas/manuais/transferir_atendimento.md": MANUAL % "Entrega o atendimento.",
    "ferramentas/dados/get_exames.json": '{"exames": ["Raio-x"]}',
}
INTEGRADO = {
    "config/agente.md": "## 1. Perfil do Agente Virtual\nAgente integrado.\n",
    "config/variaveis.md": "## Repassadas\n" + CADASTRO
    + "| PACIENTE_ID | string | Sim | — | Código do paciente. |\n| DATA | string | Não | — | Data. |\n| RESUMO | string | Sim | — | Resumo. |\n"
    + "## Funções e origem\n| Nome | Funções | Origem |\n| --- | --- | --- |\n"
    + "| PACIENTE_ID | `horarios`, `gravar` → `paciente` | `buscar_paciente` → `id` |\n| DATA | `horarios`, `gravar` → `data` | paciente |\n"
    + "| RESUMO | `transbordo` → `RESUMO` | agente |\n",
    "ferramentas/manuais/buscar_paciente.md": MANUAL % "Busca.",
    "ferramentas/manuais/horarios.md": MANUAL % "Horários.",
    "ferramentas/manuais/gravar.md": MANUAL % "Grava.",
    "ferramentas/manuais/transbordo.md": MANUAL % "Entrega.",
}


@contextlib.contextmanager
def cliente(arquivos, cenarios=None):
    with tempfile.TemporaryDirectory() as d:
        for nome, texto in arquivos.items():
            os.makedirs(os.path.dirname(os.path.join(d, nome)), exist_ok=True)
            io.open(os.path.join(d, nome), "w", encoding="utf-8").write(texto)
        arq = os.path.join(d, "testes.json")
        io.open(arq, "w", encoding="utf-8").write(json.dumps(cenarios or {}, ensure_ascii=False))
        yield d, arq


def pede(d, arq, cenario, *pedidos):
    """Fala com o servidor de funções de verdade, como a CLI falaria."""
    p = subprocess.run([sys.executable, os.path.join(SKILL, "simular.py"), "--servidor", d, arq, cenario], capture_output=True, text=True,
                       input="".join(json.dumps({"jsonrpc": "2.0", "id": i, "method": m, "params": x}) + "\n" for i, (m, x) in enumerate(pedidos)),
                       encoding="utf-8", timeout=60)
    return [json.loads(l)["result"] for l in p.stdout.splitlines()]


def chama(d, arq, cenario, *funcoes):
    return [(r["content"][0]["text"], bool(r.get("isError")))
            for r in pede(d, arq, cenario, *(("tools/call", {"name": f, "arguments": {}}) for f in funcoes))]


PROMPTS = []


def roda(d, arq, roteiro, *args):
    """main() com o modelo trocado. roteiro(papel, mensagem) -> eventos do turno, ou exceção."""
    class Processo:
        def __init__(self, papel):
            self.papel = papel

        def kill(self):
            pass

    S.abre = lambda tmp, prompt, *extra: PROMPTS.append(prompt) or Processo("agente" if extra else "paciente")
    S.turno = lambda proc, msg: roteiro(proc.papel, msg)
    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        codigo = S.main(d, arq, *args)
    md = arq[:-5] + ".md"
    return codigo, saida.getvalue(), io.open(md, encoding="utf-8").read() if os.path.isfile(md) else ""


# 1. Funções e parâmetros, nos dois tipos de agente
with cliente(BASE) as (d, _):
    fs = {f["name"]: f["inputSchema"] for f in S.funcoes(d)}
assert not fs["get_exames"]["properties"], "leitura de base não é parâmetro: %s" % fs
assert set(fs["transferir_atendimento"]["properties"]) == {"resolvido", "fila"} and fs["transferir_atendimento"]["required"] == ["resolvido"], fs
M = "ferramentas/manuais/transferir_atendimento.md"
with cliente(dict(BASE, **{M: BASE[M] + "\n## 3. Exemplos Práticos de Diálogos\nPaciente: quero marcar.\n"})) as (d, _):
    assert "quero marcar" not in json.dumps(S.funcoes(d), ensure_ascii=False), "a seção de exemplos não se cola: o agente na plataforma não a recebe"
with cliente({k: v for k, v in BASE.items() if "get_exames" not in k}) as (d, _):
    ft = {f["name"]: f["inputSchema"] for f in S.funcoes(d)}
assert set(ft["transferir_atendimento"]["properties"]) == {"resolvido", "fila"}, "pré-atendimento sem função de consulta não é integrado: %s" % ft
with cliente(INTEGRADO) as (d, _):
    fi = {f["name"]: f["inputSchema"] for f in S.funcoes(d)}
assert set(fi["horarios"]["properties"]) == set(fi["gravar"]["properties"]) == {"PACIENTE_ID", "DATA"}, "célula com várias funções: %s" % fi
assert not fi["buscar_paciente"]["properties"], "a coluna Origem não é parâmetro: %s" % fi
assert fi["gravar"]["required"] == ["PACIENTE_ID"], fi
outro_nome = INTEGRADO["config/variaveis.md"].replace("| Nome | Funções | Origem |", "| Nome | Parâmetro | Regras |")
with cliente(dict(INTEGRADO, **{"config/variaveis.md": outro_nome})) as (d, _):
    assert {f["name"]: f["inputSchema"] for f in S.funcoes(d)} == fi, "a coluna Funções também se chama Parâmetro"
curinga = INTEGRADO["config/variaveis.md"].replace("`horarios`, `gravar` → `data`", "`hora*`, `gravar` → `data`")
with cliente(dict(INTEGRADO, **{"config/variaveis.md": curinga})) as (d, _):
    assert {f["name"]: f["inputSchema"] for f in S.funcoes(d)} == fi, "`hora*` vale por todas as funções que começam assim"
assert all(map(S.FINAL.search, ("17_finalizar_atendimento_sem_agendamento", "12_encaminha_atendimento_fila", "set_transbordo_geral")))
assert not any(map(S.FINAL.search, ("10_realizar_agendamento_exames", "anexar_encaminhamento", "finalizar_agendamento"))), "encaminhamento é pedido médico"
longo = BASE["config/variaveis.md"].replace("| Exames, Central |", "| ver Valores longos |")
with cliente(dict(BASE, **{"config/variaveis.md": longo})) as (d, _):
    fv = {f["name"]: f["inputSchema"] for f in S.funcoes(d)}["transferir_atendimento"]
assert S.defeitos(fv, {"resolvido": "SIM", "fila": "Exames"}) == [], "sem o bloco da lista, não dá para conferir o valor"
with cliente(dict(BASE, **{"config/variaveis.md": longo + "\n## Valores longos\n\n**IA_FILA**\n\n```\nExames, Central\n```\n"})) as (d, _):
    fv = {f["name"]: f["inputSchema"] for f in S.funcoes(d)}["transferir_atendimento"]
assert fv["properties"]["fila"]["enum"] == ["Exames", "Central"], "a lista do bloco Valores longos vale como enum: %s" % fv
sem_ligacao = dict(BASE, **{"config/variaveis.md": BASE["config/variaveis.md"].split("## Regras")[0] + "\n- `__CONTATO__` — número de quem está na conversa.\n"})
with cliente(sem_ligacao) as (d, _):
    fl = {f["name"]: f["inputSchema"] for f in S.funcoes(d)}
assert set(fl["transferir_atendimento"]["properties"]) == {"IA_RESOLVIDO", "IA_FILA"}, "sem ligação escrita, as variáveis são da transferência: %s" % fl

# 2. O que derruba a chamada na plataforma
esquema = fs["transferir_atendimento"]
assert S.defeitos(esquema, {"resolvido": "SIM", "fila": ""}) == [], "campo em branco não é valor fora da lista"
assert len(S.defeitos(esquema, {"resolvido": "NAO", "fila": "Chat"})) == 1 and len(S.defeitos(esquema, {"fila": "Central"})) == 1

# 3. O sistema da clínica: base, retorno do arquivo, retorno do cenário, segunda chamada e erro
CEN = {"cenarios": {"Cenário é este": {"falas": ["Oi"], "respostas": {"horarios": "ERRO"}}, "Outro": {"falas": ["Oi"]}},
       "respostas": {"horarios": {"valor": 1}, "gravar": {"valor": 1}, "gravar#1": "ERRO", "buscar_paciente": "ok"}}
with cliente(INTEGRADO, CEN) as (d, arq):
    assert chama(d, arq, "Outro", "horarios", "gravar", "gravar") == [('{"valor": 1}', False), ("Error: Request timed out", True), ('{"valor": 1}', False)]
    assert chama(d, arq, "Cenário é este", "horarios")[0][1], "o retorno do cenário vence o do arquivo"
CEN["cenarios"]["Outro"]["respostas"] = {"gravar": {"valor": 2}, "horarios#2": "ERRO"}
with cliente(INTEGRADO, CEN) as (d, arq):
    assert chama(d, arq, "Outro", "gravar", "horarios", "horarios") == [('{"valor": 2}', False), ('{"valor": 1}', False), ("Error: Request timed out", True)], (
        "o do cenário vence também o numerado do arquivo; numerado no cenário só troca aquela chamada")
with cliente(BASE, {"Só falas": ["Oi"]}) as (d, arq):
    assert chama(d, arq, "Só falas", "get_exames", "transferir_atendimento") == [('{"exames": ["Raio-x"]}', False), ("ok", False)]
    lista = json.dumps(pede(d, arq, "Só falas", ("tools/list", {})))
    assert lista.count("31999990000") == 2 and "__CONTATO__" not in lista, "a variável da plataforma também é trocada no manual e no parâmetro: %s" % lista

# 4. A conversa: falas fixas, depois o paciente; a transferência encerra, e o que vem depois dela não aparece.
#    Paciente que desiste diante de uma pergunta responde que não precisa de mais nada: é aí que o agente encerra
CEN = {"cenarios": {"Marca": {"esperado": "marca", "falas": ["Oi"], "paciente": "Maria de Souza"}, "Dúvida": {"falas": ["Abre hoje?"], "paciente": "Ana Lima"}}}


def certo(papel, msg):
    if papel == "paciente":
        return [("texto", "FIM" if "?" in msg and "nome" not in msg else "Obrigada!\n\nFIM" if "horas" in msg else "FIM" if "nada" in msg else "Maria Souza")]
    if msg == "Oi":
        return [("texto", "Qual o seu nome?")]
    if msg == "Abre hoje?":
        return [("texto", "Abre às 8 horas.\n## não é título")]
    if msg == "Obrigada!":
        return [("texto", "Mais alguma coisa?")]
    if msg == "Não, só isso. Obrigado.":
        return [("texto", "Por nada.")]
    return [("função", "transferir_atendimento", {"resolvido": "NAO", "fila": "Chat"}), ("texto", "Até logo!")]


with cliente(BASE, CEN) as (d, arq):
    codigo, saida, md = roda(d, arq, certo, 2)
    assert codigo == 0 and md.count("### Conversa") == 4 and md.count("FIM: transferir_atendimento") == 2 and md.count("FIM: o paciente encerrou") == 2, md
    assert "PACIENTE: Obrigada!\nAGENTE: Mais alguma coisa?\nPACIENTE: Não, só isso. Obrigado.\nAGENTE: Por nada.\nFIM: o" in md, md
    assert "Esperado: marca" in md and "PACIENTE: Maria Souza" in md and "Até logo" not in md, md
    assert "Chat fora da lista" in md and "descartaria" in saida, (saida, md)
    assert len(PROMPTS) == 8 and all("[FOTO: " in p for p in PROMPTS), "o paciente manda foto mesmo quando o cenário não a descreve: o agente precisa saber como ela chega"
    # refazer um cenário troca só ele, e mudança no agente aparece no resumo
    io.open(os.path.join(d, "config/agente.md"), "a", encoding="utf-8").write("Regra nova.\n")
    _, saida, md2 = roda(d, arq, lambda p, m: [("função", "transferir_atendimento", {"resolvido": "SIM"})], 1, "Marca")
    assert md2.count("### Conversa") == 3 and "Abre às 8 horas" in md2 and "outra versão do agente: Dúvida" in saida, (saida, md2)
    # falha técnica: tenta de novo uma vez, e a segunda não conta como teste
    vezes = []

    def cai(papel, msg):
        vezes.append(msg)
        raise RuntimeError("limite atingido")

    _, saida, md3 = roda(d, arq, cai, 1)
    assert len(vezes) == 4 and md3.count("ERRO: limite atingido") == 2 and "não conta" in saida, (vezes, saida)
    # o paciente que sai do papel, ou dá o nome ou o e-mail do dono do computador, não chega ao arquivo: a conversa é refeita
    for solta in ("Sou um agente de IA.", "Posso ajudar com a simulação de paciente.", "Não consigo responder como paciente.", "Não estou no papel de atendimento.", "Não sou atendente da clínica, e sim o paciente.",
                  "Segundo o briefing, ela muda de ideia.", "A mensagem que você colou é da clínica.", "Mensagem como Maria: sim.", "Escreva para fulano@empresa.com.br") + (("Meu nome é %s." % S.DONO,) if " " in S.DONO else ()):
        respostas = iter([solta, "Você é uma IA? Recebi mensagem como essa ontem, sou paciente particular, e o papel do pedido está comigo. Eu ia mesmo marcar"])
        fala = lambda p, m: [("texto", next(respostas))] if p == "paciente" else certo(p, m)
        md4 = roda(d, arq, fala, 1, "Marca")[2].split("## Dúvida")[0]
        assert solta not in md4 and "Eu ia mesmo" in md4 and "ERRO" not in md4, (solta, md4)
    # função inventada pelo modelo fica marcada na conversa, em vez de derrubar a rodada inteira
    inventa = lambda p, m: [("texto", "FIM")] if p == "paciente" else [("função", "gravar_tudo", {}), ("texto", "Pronto.")]
    md5 = roda(d, arq, inventa, 1, "Marca")[2]
    assert "FUNÇÃO: gravar_tudo {} ⚠ DESCARTADA: não existe\nAGENTE: Pronto." in md5, md5

# 5. Não gasta cota com arquivo errado: função integrada sem retorno, nome de função ou de cenário que não existe
with cliente(INTEGRADO, {"cenarios": {"A": {"falas": ["Oi"]}}, "respostas": {"horarios": "ok", "gravar": "ok"}}) as (d, arq):
    codigo, saida, _ = roda(d, arq, certo, 1)
    assert codigo == 1 and "buscar_paciente" in saida and "transbordo" not in saida, saida
with cliente(INTEGRADO, {"cenarios": {"A": {"falas": ["Oi"]}}, "respostas": {"horarios": "ok", "buscar_paciente": "ok", "gravar#2": "ERRO"}}) as (d, arq):
    codigo, saida, _ = roda(d, arq, certo, 1)
    assert codigo == 1 and "gravar" in saida, "só a 2ª chamada tem retorno: a 1ª sairia inventada. %s" % saida
for errado in ({"cenarios": {"A": {"falas": ["Oi"]}}, "respostas": {"get_exame": "ERRO"}}, {"A": {"falas": "Oi"}},
               {"cenarios": {"A": {"falas": ["Oi"], "resposta": {}}}}, {"cenarios": {"A": {"falas": ["Oi"], "paciente": "Só quer saber o valor."}}}):
    with cliente(BASE, errado) as (d, arq):
        assert roda(d, arq, certo, 1)[0] == 1, errado
with cliente(BASE, CEN) as (d, arq):
    assert roda(d, arq, certo, 1, "Marcação")[0] == 1
print("simular_teste: ok")
