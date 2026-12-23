"""Gera os gráficos do README em SVG. Mudou um número: edite os dados e rode `python assets/gerar.py`."""
import re
import subprocess
import sys
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr
import xml.dom.minidom

AQUI = Path(__file__).parent
BG, INK, CINZA, FRACO, LINHA, LIMAO = "#0a0a0a", "#f0f0ee", "#a3a3a0", "#7d7d7a", "#262625", "#a3e635"
FONTE = "Geist,-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

# ---------------------------------------------------------------- dados
HEROI = [("7", "skills"), ("2", "integrações"), ("3", "runtimes"), ("~838", "tokens por sessão")]

# (comportamento, skill, acertos e total antes, acertos e total depois, com o que se compara)
TESTES = [
    ("Barra ordem em imagem e pedido de JSON", "dinâmico e estático", 0, 3, 3, 3, "versão anterior"),
    ("Lê a foto do pedido sem comentar o que é clínico", "dinâmico e estático", 0, 3, 3, 3, "versão anterior"),
    ("Diz na descrição da variável que valor ela aceita", "dinâmico, por variável", 1, 16, 16, 16, "versão anterior"),
    ("Aponta prompt escrito em XML como defeito", "auditoria", 0, 3, 3, 3, "versão anterior"),
    ("Avisa o que precisa ser refeito na plataforma", "fix", 0, 3, 2, 2, "sem a skill"),
    ("Pergunta os dados antes de escrever ao cliente", "relatório homolog", 0, 2, 2, 2, "versão anterior"),
    ("Testa o agente antes de entregar o relatório", "relatório homolog", 0, 3, 12, 12, "versão anterior"),
    ("Cria o agente sem copiar um cliente pronto", "clinux", 0, 1, 2, 2, "versão anterior"),
    ("Acha todos os defeitos plantados", "auditoria, metade do texto", 3, 3, 3, 3, "versão anterior"),
]

# (skill, tokens hoje, tokens antes ou None): SKILL.md + arquivos de apoio, tiktoken o200k_base
CUSTO = [
    ("novo-clinux", 22159, None), ("novo-dinamico", 17888, None), ("novo-estatico", 17828, None),
    ("novo-animati", 12522, None), ("auditoria", 4389, 7600),
    ("relatorio-homolog", 4131, None), ("fix", 1205, 2800),
]

# ---------------------------------------------------------------- desenho
def t(x, y, s, tam=14, cor=INK, peso=400, fim=False, mono=False, extra=""):
    return (f'<text x="{x}" y="{y}" font-size="{tam}" fill="{cor}" font-weight="{peso}"'
            f'{" text-anchor=\"end\"" if fim else ""}{f" font-family=\"{MONO}\"" if mono else ""} {extra}>{s if "<tspan" in s else escape(s)}</text>')

def linha(y, x1=40, x2=840):
    return f'<path d="M{x1} {y}H{x2}" stroke="{LINHA}"/>'

def limao(s):
    return f'<tspan fill="{LIMAO}">{escape(s)}</tspan>'

def grava(nome, h, titulo, corpo):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 {h}" role="img" aria-label={quoteattr(titulo)} font-family="{FONTE}">'
           f'<rect x=".5" y=".5" width="879" height="{h-1}" rx="14" fill="{BG}" stroke="{LINHA}"/>{corpo}</svg>')
    xml.dom.minidom.parseString(svg.encode())  # falha aqui se o SVG sair malformado
    (AQUI / nome).write_text(svg + "\n", encoding="utf-8", newline="\n")

def topo(rotulo, *linhas):
    return t(40, 46, rotulo.upper(), 13, FRACO, mono=True, extra='letter-spacing="2"') + "".join(
        t(40, 84 + 34 * i, l, 27, INK, 650, extra='letter-spacing="-.4"') for i, l in enumerate(linhas))

def heroi():
    logo = (AQUI / "logo.svg").read_text(encoding="utf-8")
    defs = "".join(re.findall(r"<linearGradient.*?</linearGradient>", logo))
    marca = "".join(re.findall(r"<polygon.*?/>", logo))
    ondas = "".join(f'<path transform="translate(205 196) scale({.5+.16*i:.2f})" d="M0 -190L165 95H-165Z" fill="none" stroke="{LIMAO}" '
                    f'stroke-width="1.2" vector-effect="non-scaling-stroke" opacity="{.30-.024*i:.3f}"/>' for i in range(3, 10))
    c = f'<defs>{defs}<clipPath id="q"><rect width="880" height="340" rx="14"/></clipPath></defs><g clip-path="url(#q)">{ondas}</g>'
    c += f'<g transform="translate(62 25) scale(.56)">{marca}</g>'
    c += t(440, 108, "Agent Builder", 50, INK, 700, extra='letter-spacing="-1.5"')
    c += t(440, 146, "Skills para criar, auditar e documentar", 18, CINZA) + t(440, 171, "agentes de atendimento por WhatsApp.", 18, CINZA)
    for (n, r), x in zip(HEROI, (440, 520, 628, 728)):
        c += t(x, 236, n, 28, LIMAO if n.startswith("~") else INK, 700) + t(x, 258, r, 14, FRACO)
    c += t(440, 304, "Cada regra vem com o motivo ao lado.", 14, CINZA)
    grava("hero.svg", 340, "Agent Builder: skills para criar, auditar e documentar agentes de atendimento por WhatsApp. "
          + ", ".join(f"{n} {r}" for n, r in HEROI), c)

def bolas(x, y, ok, n, cor):
    p, r, col = (13, 5, 8) if n > 6 else (20, 7, n)  # muitas execuções: fileiras de 8
    return "".join(f'<circle cx="{x+r+p*(i%col)}" cy="{y + (i//col - (n-1)//col/2)*p}" r="{r-.75}" fill="{cor if i < ok else "none"}" stroke="{cor if i < ok else "#4a4a49"}" stroke-width="1.5"/>' for i in range(n))

def comparativo():
    c = topo("Testes com braço de controle", "O pedido é o mesmo.", limao("Muda a skill,") + " muda o resultado.")
    c += t(408, 158, "ANTES", 13, FRACO, mono=True) + t(630, 158, "AGORA", 13, LIMAO, mono=True)
    y = 170
    for nome, sk, a, na, d, nd, base in TESTES:
        c += linha(y) + t(40, y + 24, nome, 14.5, INK, 550) + t(40, y + 43, f"{sk} · contra {base}" if base != "sem a skill" else f"{sk} · contra nenhuma skill", 13, FRACO)
        c += bolas(408, y + 29, a, na, "#c9c9c6") + t(590, y + 34, f"{a}/{na}", 14, CINZA, fim=True, mono=True)
        c += bolas(630, y + 29, d, nd, LIMAO) + t(840, y + 34, f"{d}/{nd}", 14, INK, 600, fim=True, mono=True)
        y += 58
    c += linha(y) + t(40, y + 28, "Cada ponto é uma execução (na terceira linha, uma variável). As amostras são pequenas:", 14, FRACO)
    c += t(40, y + 48, "servem para pegar regressão, não para estatística. Na última linha não houve ganho de acerto:", 14, FRACO) + t(40, y + 68, "só a skill ficou menor.", 14, FRACO)
    grava("comparativo.svg", y + 92, "Acertos antes e agora. " + ". ".join(f"{n}: {a} de {na} antes, {d} de {nd} agora" for n, _, a, na, d, nd, _ in TESTES), c)

def antes_depois():
    def bal(x, y, w, l, eu=False):
        h = 22 + 20 * len(l)
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{"#1d2b12" if eu else "#1b1b1a"}"/>' + "".join(t(x + 14, y + 26 + 20 * i, s, 14) for i, s in enumerate(l))
    c = topo("O defeito que não aparece em teste", "O agente disse que ia transferir.", limao("Ninguém foi chamado."))
    c += f'<path d="M440 150V404" stroke="{LINHA}"/>'
    for x, rot, cor in ((40, "SEM A REGRA", FRACO), (480, "COM A REGRA", LIMAO)):
        c += t(x, 166, rot, 13, cor, mono=True, extra='letter-spacing="1.5"') + bal(x + 90, 184, 270, ["Quero falar com uma pessoa"], True)
    c += bal(40, 240, 300, ["Claro! Estou te encaminhando para", "a nossa equipe agora."])
    c += t(40, 338, "nenhuma função executada", 14, "#f2a7a0", mono=True) + t(40, 364, "O paciente espera. A fila está vazia.", 14, CINZA)
    c += f'<rect x="480" y="240" width="360" height="82" rx="12" fill="none" stroke="{LIMAO}" stroke-opacity=".55"/>'
    c += t(496, 266, "transferir_atendimento(", 13.5, LIMAO, mono=True) + t(512, 287, 'fila_atendimento: "Agendamento"', 13.5, INK, mono=True) + t(496, 308, ")", 13.5, LIMAO, mono=True)
    c += t(480, 350, "O atendente recebe o caso na fila certa.", 14, CINZA) + t(480, 372, "O aviso ao paciente sai da plataforma.", 14, CINZA)
    c += linha(404) + t(40, 432, "Conversa ilustrativa. O defeito é real: apareceu numa auditoria feita sem a skill.", 14, FRACO)
    grava("antes-depois.svg", 456, "Sem a regra, o agente escreve que vai transferir e nenhuma função é executada. Com a regra, ele executa a função de transbordo com a fila certa.", c)

def runtime():
    c = topo("O que chega ao modelo", "Regra escrita onde o modelo não lê", limao("é regra que não existe."))
    R = [("Perfil, Diretrizes, Conduta e Segurança", "config/agente.md", "todo turno", LIMAO), ("Objetivo e Condições de cada função", "ferramentas/manuais/", "todo turno", LIMAO),
         ("Schema das funções", "cadastro na plataforma", "todo turno", LIMAO), ("Base de conhecimento", "ferramentas/dados/", "só quando a função é chamada", INK),
         ("Card do atendente", "config/clienteinfo.json", "nunca", FRACO), ("Material do cliente e relatórios", "origem/ e relatorios/", "nunca", FRACO)]
    y = 142
    for a, b, q, cor in R:
        c += linha(y) + f'<circle cx="46" cy="{y+23}" r="4.5" fill="{cor if cor != FRACO else "none"}" stroke="{cor}" stroke-width="1.5"/>'
        c += t(66, y + 28, a, 15, INK if cor != FRACO else CINZA, 550) + t(392, y + 28, b, 14, FRACO, mono=True) + t(840, y + 28, q, 14, cor, 600, fim=True)
        y += 46
    c += linha(y) + t(40, y + 28, "O que vai em todo turno é pago em todo turno. As skills usam esta tabela para decidir onde escrever.", 14, FRACO)
    grava("runtime.svg", y + 52, "O que chega ao modelo. " + ". ".join(f"{a}: {q}" for a, _, q, _ in R), c)

def fluxo():
    c = topo("Do material ao agente no ar", "Uma skill diagnostica, outra corrige.", limao("Quem aprova é você."))
    P = [("Criar", "/agv-novo-*", ["Monta a ficha e", "pergunta o que", "falta antes de", "escrever"]), ("Auditar", "/agv-auditoria", ["Devolve um plano", "com arquivo, linha", "e efeito. Não", "aplica nada"]),
         ("Aprovar", "você", ["Marca os itens", "que entram. O", "resto fica como", "está"]), ("Corrigir", "/agv-fix", ["Aplica só o que", "foi aprovado e", "avisa o que", "refazer na tela"]),
         ("Documentar", "/agv-relatorio-*", ["Simula conversas", "e gera o relatório", "do cliente, com", "os testes no fim"])]
    for i, (a, b, l) in enumerate(P):
        x, v = 40 + 164 * i, i == 2
        c += f'<rect x="{x}" y="148" width="144" height="184" rx="12" fill="{LIMAO if v else "#141413"}" stroke="{LIMAO if v else LINHA}"/>'
        c += t(x + 14, 178, a, 18, BG if v else INK, 700) + t(x + 14, 200, b, 12, "#26380a" if v else LIMAO, mono=True)
        c += "".join(t(x + 14, 232 + 22 * k, s, 14, "#1c2a08" if v else CINZA) for k, s in enumerate(l))
        if i < 4: c += f'<path d="M{x+149} 240h9m-4 -4l4 4l-4 4" fill="none" stroke="{FRACO}" stroke-width="1.5"/>'
    grava("fluxo.svg", 364, "Fluxo: criar, auditar, aprovar, corrigir, documentar. A aprovação do plano é sua.", c)

def custo():
    fmt = lambda n: f"{n/1000:.1f}k".replace(".", ",")
    mx, y = CUSTO[0][1], 152
    c = topo("Custo na sua sessão", "Parada, a suíte custa pouco.", limao("O peso só entra quando a skill roda."))
    for n, a, antes in CUSTO:
        c += t(40, y + 14, n, 14, INK, 550)
        if antes: c += f'<rect x="200" y="{y+2}" width="{antes/mx*520:.0f}" height="14" rx="4" fill="none" stroke="#5a5a58" stroke-dasharray="3 3"/>'
        c += f'<rect x="200" y="{y+2}" width="{a/mx*520:.0f}" height="14" rx="4" fill="{LIMAO if antes else "#8e8e8c"}"/>'
        c += t(212 + (antes or a) / mx * 520, y + 14, fmt(a) + (f"  (era {fmt(antes)})" if antes else ""), 13, INK if antes else CINZA, mono=True)
        y += 30
    c += linha(y + 10) + t(40, y + 38, "Tokens lidos ao disparar, com os arquivos de apoio, medidos com tiktoken na v2.23.0.", 14, FRACO)
    c += t(40, y + 56, "Em verde, as enxugadas na v2.16.0. Parado, o conjunto soma ~838, pela estimativa do Claude Code.", 14, FRACO)
    grava("custo.svg", y + 80, "Tokens lidos quando cada skill dispara. " + ", ".join(f"{n}: {fmt(a)}" for n, a, _ in CUSTO), c)

def verificador():
    """Trecho da saída real do verificador na clínica fictícia dos testes."""
    r = subprocess.run([sys.executable, "-X", "utf8", "skills/agv-auditoria/verificar.py", "evals/auditoria-fixture/fixture/ClinicaAurora"],
                       cwd=AQUI.parent, capture_output=True, encoding="utf-8", check=False).stdout.splitlines()
    quero = ("agente.md tem 4", "instrução de destaque", "despedida ou aviso", "Regras Críticas", "formulação literal", "bloco Bordas", "__IA_OBS", "clienteinfo.json é", "get_convenios.md: cabeçalho")
    vi = [l for l in r if any(q in l for q in quero)]
    assert len(vi) == len(quero), "a saída do verificar.py mudou: revise os trechos"
    custo_turno = f"{int(re.search(r'(\d+) tokens', ' '.join(r))[1]):,}".replace(",", ".")
    c = topo("Saída real, clínica fictícia", "O verificador lê a configuração", limao("e aponta o que está errado."))
    c += '<rect x="40" y="142" width="800" height="348" rx="12" fill="#141413" stroke="#262625"/>' + t(62, 174, "$ python verificar.py ClinicaAurora", 14, CINZA, mono=True)
    y = 206
    for l in vi:
        k, txt = l.split(None, 1)
        c += t(62, y, k, 14, LIMAO if k == "OK" else "#f2a7a0", 600, mono=True) + t(128, y, txt, 14, INK if k == "FALHA" else CINZA, mono=True)
        y += 26
    c += t(62, y, f"… mais {len(r) - 3 - len(vi)} linhas", 14, FRACO, mono=True) + t(62, y + 30, f"Custo do agente por turno: {custo_turno} tokens, sem o schema", 14, INK, 600)
    grava("verificador.svg", 514, "Saída do verificador na clínica fictícia: " + "; ".join(" ".join(l.split()) for l in vi), c)

def plano():
    """Item 3 da auditoria guardada em evals/calibracao/calib-aud-boa/resposta.md, resumido."""
    c = topo("Um item do plano de auditoria", "O agente promete responder horário.", limao("Nenhuma função devolve horário."))
    c += f'<rect x="740" y="30" width="100" height="30" rx="15" fill="none" stroke="#f2a7a0"/>' + t(790, 50, "Alto", 14, "#f2a7a0", 600, extra='text-anchor="middle"')
    y = 142
    for rot, ls, cor in (("Onde", ["agente.md, linhas 31 e 42. Os dados só têm convênios e resultados."], CINZA),
                         ("Efeito", ["O modelo inventa um horário e encerra a conversa como resolvida.", "Fica registrada como certa uma resposta falsa."], INK),
                         ("Correção", ["Criar get_horarios com os dados do cliente. Até lá, mandar essa", "demanda para uma pessoa, com uma fila definida."], INK)):
        h = 24 + 24 * len(ls)
        c += linha(y) + t(40, y + 30, rot, 15, LIMAO, 600) + "".join(t(170, y + 30 + 24 * i, l, 15.5, cor) for i, l in enumerate(ls))
        y += h
    c += linha(y) + t(40, y + 30, "Você responde quais itens entram, e a /agv-fix aplica só esses. Item resumido de uma auditoria real", 14, FRACO) + t(40, y + 50, "da clínica fictícia dos testes.", 14, FRACO)
    grava("plano.svg", y + 74, "Item do plano. Onde: agente.md, linhas 31 e 42. Efeito: o modelo inventa um horário e encerra como resolvido. Correção: criar get_horarios; até lá, mandar para uma pessoa.", c)

for f in (verificador, plano, heroi, comparativo, antes_depois, runtime, fluxo, custo): f()
