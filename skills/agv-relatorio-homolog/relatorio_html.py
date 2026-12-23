"""Converte o relatório em Markdown para HTML no padrão visual Escallo e, havendo navegador, para PDF.

Uso:  python relatorio_html.py <relatorio.md>
Gera, ao lado do .md, o .html e o .pdf de mesmo nome, e aponta a linha com termo interno, que o cliente não deve ler.

Convenções de leitura do Markdown:
  # Título — Agente                capa; o que vem depois do travessão sai na linha de baixo
  tabela "Campo | Conteúdo"        dados da capa (a primeira tabela antes do primeiro ##): atalho e canal de teste vão no
                                   painel azul, o resto na ficha; "Data · Revisão" vira dois campos
  ## N. Título                     seção
  ## Anexo A — Título              anexo
  *parágrafo todo em itálico*      nota em cinza, no começo da seção ou logo depois do total dos testes
  ### Subtítulo                    grupo; dois grupos só com texto e lista ficam lado a lado, e as listas de "O agente
                                   cobre" e "O agente não faz" ganham sinal próprio
  lista de opções com "→"          menu, um bloco por item de primeiro nível: "→ Destino" no fim do item marca o destino (sinal
                                   verde se contém "encerra", seta se encaminha), "N · " no início é o número da opção e
                                   "(nota)" no fim vira texto secundário
  célula "N de M"                  em negrito, com sinal laranja, quando N é diferente de M
  "N de M conversas como esperado" total dos testes, com sinal verde quando N = M e laranja quando não
  bloco de código                  mensagem de WhatsApp, em balão
  Elaborado por ...                fecho do documento

No PDF: tabela e lista numerada de até 10 linhas, balão e bloco do menu não se partem entre páginas; tabela maior se divide
por linha, com o cabeçalho repetido; o título acompanha o que vem depois dele; o rodapé traz o nome do documento e "Página
N de M". Na tela: barra lateral com as seções no computador, uma coluna no celular.

A fonte é a Inter (inter-latin.woff2, licença em inter-OFL.txt), embutida no HTML; sem o arquivo, vale a do sistema.
A variável de ambiente RELATORIO_MARCA, se definida, aparece numa linha acima do título da capa.
"""
import base64, html, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path
from urllib.parse import quote


def icone(traco, cor="#FFFFFF", circulo=""):
    c = f'<circle cx="8" cy="8" r="8" fill="{circulo}"/>' if circulo else ""
    return 'url("data:image/svg+xml,' + quote(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16">{c}<path d="{traco}" fill="none" stroke="{cor}" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>') + '")'


# Verde e laranja só em sinal, sempre com texto ao lado: o documento precisa se ler impresso em preto e branco.
# O :not(:last-child) das regras de página é de propósito: o break-after do último filho passa para o bloco que o contém, que
# assim cola no seguinte, e a página acaba quebrando no meio de uma tabela.
CSS = f""":root{{--sim:{icone("M3 8.6l3.2 3.2L13 4.6", "#1C1C1E")};--nao:{icone("M3.5 8h9", "#6C6C70")};
--vai:{icone("M2.5 8h10.5M9 4l4 4-4 4", "#6C6C70")};--certo:{icone("M4.5 8.3l2.3 2.3 4.7-4.9", circulo="#008932")};
--difere:{icone("M8 4.2v4.4M8 11.7v.1", circulo="#C55300")}}}""" + """
:root{--ink:#1C1C1E;--sec:#6C6C70;--azul:#0066B3;--cinza:#F2F2F7;--linha:#D1D1D6;--f:Inter,-apple-system,"Segoe UI",Roboto,sans-serif;
--titulo:34px/41px var(--f);--secao:22px/28px var(--f);--grupo:17px/24px var(--f);--corpo:17px/26px var(--f);
--tabela:15px/21px var(--f);--nota:13px/18px var(--f);--pad:12px}
*{box-sizing:border-box}html{-webkit-print-color-adjust:exact;print-color-adjust:exact;-webkit-text-size-adjust:100%}
body{margin:0;background:#fff;color:var(--ink);font:400 var(--corpo);overflow-wrap:break-word}
h1,h2,h3,p,ul,ol,dl,dd,pre{margin:0}h1,h2,h3{text-wrap:balance}b,strong{font-weight:600}
a,code{color:var(--azul);overflow-wrap:anywhere}code{font:inherit;font-weight:600}code,.tel{white-space:nowrap}td code,th code{white-space:normal}
main{max-width:768px;margin:0 auto;padding:32px 24px 72px}section{padding-top:48px}
h2{font:700 var(--secao);letter-spacing:-.014em}h2 span{margin-right:.3em;font-weight:400;color:var(--sec)}
h3{margin-top:24px;font:600 var(--grupo);letter-spacing:-.01em}
p{margin-top:8px;max-width:666px;text-wrap:pretty}.esc,.ft{font:400 var(--tabela);color:var(--sec)}.ft,.tb+p,.cards+p,pre+p{margin-top:16px}
.total{padding-left:32px;background:var(--certo) 0 3px/20px no-repeat}.total.dif{background-image:var(--difere)}.total+.esc{padding-left:32px}
ul,ol{margin-top:8px;padding-left:24px}li{margin-top:4px;text-wrap:pretty}
ol{padding:0;list-style:none}ol>li{position:relative;margin:0;padding:8px 0 8px 24px}ol>li::before{content:counter(list-item);position:absolute;left:0;font-weight:600}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(280px,100%),1fr));gap:28px 32px;margin-top:24px}.cols h3{margin:0}.cols ul,.cols p{font:400 var(--tabela)}
.sim,.nao{padding:0;list-style:none}.sim>li,.nao>li{margin-top:8px;padding-left:24px;background:var(--sim) 0 2px/16px no-repeat}.nao>li{background-image:var(--nao)}
pre{width:fit-content;max-width:min(100%,520px);margin-top:12px;padding:16px 20px;font:400 var(--tabela);white-space:pre-wrap;overflow-wrap:anywhere;background:var(--cinza);border-radius:20px 20px 20px 4px}
.capa{display:flex;flex-wrap:wrap;gap:24px;justify-content:space-between;align-items:flex-end;padding:32px;background:var(--azul);color:#fff;border-radius:12px}
.marca{font:700 var(--nota);letter-spacing:.14em}.capa .marca{flex:0 0 100%;margin:0}
h1{max-width:10em;font:700 var(--titulo);letter-spacing:-.02em}h1+p{margin-top:4px;font:400 var(--secao);letter-spacing:-.014em}
dt{font:400 var(--nota)}.capa dl{width:calc((100% + 16px)/3 - 32px)}.capa dd{font:600 var(--corpo)}.capa dd+dt{margin-top:12px}
.capa a{color:#fff}.capa code{display:inline-block;margin-top:4px;padding:8px 20px;font:700 var(--secao);white-space:normal;background:#fff;border-radius:20px 20px 20px 4px}
.ficha{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px 24px;margin-top:24px}.ficha dt{color:var(--sec)}.ficha dd{font:600 var(--tabela);overflow-wrap:anywhere;text-wrap:balance}
.tb{width:calc(100% + 24px);margin:16px -12px 0;border-spacing:0;font:400 var(--tabela)}h2+.tb{margin-top:12px}ol+.tb{margin-top:28px}
.tb th,.tb td{padding:var(--pad) 12px;text-align:left;vertical-align:top;font-weight:400;text-wrap:pretty}
.tb thead th{padding:0 12px 8px;font:400 var(--nota);color:var(--sec);vertical-align:bottom}.tb tbody th{font-weight:600}.tb.frase tbody th{font-weight:400}
.tb tbody tr:nth-child(odd)>*{background:var(--cinza)}.tb tbody tr>:first-child{border-radius:8px 0 0 8px}.tb tbody tr>:last-child{border-radius:0 8px 8px 0}
.tb .n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}.tb .dif{padding-left:20px;font-weight:600;background:var(--difere) 0 50%/14px no-repeat}
.leg{margin-top:16px;font:400 var(--nota);color:var(--sec)}.leg span{display:inline-block;margin-right:24px}
.vai,.fim{padding-left:24px;background:var(--vai) 0 .15em/16px no-repeat}.fim{background-image:var(--certo)}
.cards,.cards ul{margin:0;padding:0;list-style:none}.cards{margin-top:8px;font:400 var(--tabela)}.vo{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}.card{margin:0 -12px;padding:var(--pad) 12px;border-radius:8px}.card:nth-child(odd){background:var(--cinza)}
.op{margin:0;padding:4px 0 0 24px}.lin{display:flex}.lin>b,.grade b{flex:0 0 24px}.lin>span:nth-child(2){flex:1;padding-right:16px}.card>.lin{font-weight:600}.dest{flex:0 0 224px;font-weight:400}
.nota{font-weight:400;color:var(--sec)}
.grade{margin:4px 224px 0 0;padding-left:24px;columns:180px 2;column-gap:8px}.grade li{display:flex;padding:1px 0;break-inside:avoid}.grade li::before{content:none}
.grade b{font-weight:400;color:var(--sec)}.grade .grade{margin-right:0;padding:0;columns:1}.grade .tem{column-span:all}
nav a{display:flex;align-items:center;min-height:28px;padding:4px 8px;border-radius:8px;font:400 var(--nota);color:var(--ink);text-decoration:none}
nav a[aria-current]{background:#E0E0E6;font-weight:600}nav p{margin:20px 0 4px;padding:0 8px;font:400 var(--nota);color:var(--sec)}nav .marca{margin:0 0 24px;font-weight:700;color:#001D7E}
.barra{display:flex;justify-content:flex-end;gap:12px;margin-bottom:16px}button{padding:8px 16px;font:600 var(--tabela);color:#fff;background:var(--azul);border:0;border-radius:8px;cursor:pointer}
.menu{color:var(--azul);background:var(--cinza)}:focus-visible{outline:2px solid var(--azul);outline-offset:2px}
@media screen and (min-width:1000px){body{display:grid;grid-template-columns:264px minmax(0,1fr)}main{width:100%}.menu{display:none}
nav{display:block;position:sticky;inset:0 auto auto;width:auto;height:100vh;margin:0;padding:28px 16px;overflow:auto;background:var(--cinza);border:0}}
@media screen and (max-width:999px){button,nav a{min-height:44px}nav{width:min(320px,calc(100vw - 48px));max-height:calc(100% - 48px);margin:24px 24px auto auto;padding:12px;border:1px solid var(--linha);border-radius:12px}}
@media screen and (max-width:600px){.imprimir,.tb thead{display:none}.capa{padding:24px}.capa dl{width:100%}.ficha{grid-template-columns:repeat(2,minmax(0,1fr))}
.tb,.tb tbody,.tb tr,.tb th,.tb td{display:block}.tb tbody tr{padding:var(--pad) 12px;border-radius:8px}.tb tbody tr:nth-child(odd){background:var(--cinza)}
.tb tbody th,.tb tbody td{padding:0}.tb.frase tbody th{font-weight:600}.tb td{margin-top:4px}.tb .n{text-align:left}[data-c]:not(:empty)::before{content:attr(data-c) ": ";font-weight:400;color:var(--sec)}
.grade{margin-right:0;columns:1}.lin{flex-wrap:wrap}.lin>span:nth-child(2){padding:0}.dest{flex:1 0 100%;margin:4px 0 0 24px}}
@media print{:root{--titulo:26pt/32pt var(--f);--secao:17pt/22pt var(--f);--grupo:13pt/18pt var(--f);--corpo:12pt/18pt var(--f);
--tabela:11pt/14.5pt var(--f);--nota:10pt/13.5pt var(--f);--pad:8px}
nav,.barra{display:none}main{max-width:none;padding:0 17mm}section{margin-top:36px;padding:0}header+section{margin-top:28px}
.capa{margin:0 -17mm;padding:40px 17mm 32px;border-radius:0}.capa dl{width:calc((100% - 48px)/3)}
h2,h3,tr,p,li,ol:not(:has(>:nth-child(11))),pre,.curta,.card,.lin,.cols,.ficha{break-inside:avoid}h2,h3,.esc:not(:last-child),.leg,p:has(+.tb,+ul,+ol,+pre,+.esc),.card>.lin:not(:last-child){break-after:avoid}
.ft,li+li:not([class]):last-child,tr+tr:last-child{break-before:avoid}li:not([class]):first-child:has(+li),tr:first-child:has(+tr){break-after:avoid}thead{display:table-header-group}}"""

# o documento é lido pelo cliente: termo da configuração, nome de modelo e recado de trabalho não entram
INTERNO = re.compile(r"\btransbord\w*|\b(?:sentinelas?|prompts?|json|frase literal|haiku|sonnet|claude|gpt|openai|anthropic)\b|(?-i:\b(?:SIM|NAO)\b)"
                     r"|(?<![\w@])_*(?:\d+_)?[a-z]+_\w+|\b\w+\.(?:md|py)\b|\brelatório não deve\b|\benvi\w+ d?este relatório\b", re.I)


def internos(md):
    """(linha, termo) do que não pode chegar ao cliente. Ficam de fora o menu, transcrito como o usuário o vê, e o que quem
    pediu o relatório informou (chamado, canal, atalho, responsável)."""
    capa = [celulas(l) for l in md.split("\n## ")[0].splitlines()]
    dados = [c[1].strip("`") for c in capa if len(c) > 1 and "Modelo" not in c[0]]
    menu, achados = False, []
    for n, l in enumerate(md.splitlines(), 1):
        menu ^= l.startswith("```")
        if menu:
            continue
        if re.match(r"\s*- \d+ ·", l):
            l = l.partition("→")[2]  # da opção do menu, só o destino é texto do relatório
        l = re.sub(r"https?://\S+|\S+@\S+\.\w+", "", l)
        for d in dados:
            l = l.replace(d, "")
        achados += [(n, t) for t in INTERNO.findall(l)]
    return achados


def inline(s):
    s = html.escape(s.replace("\\|", "|"), quote=False)
    # código à parte: sem isso, __IA_CAMPO__ dentro de crase vira itálico
    codigos = re.findall(r"`([^`]+)`", s)
    s = re.sub(r"`[^`]+`", "\x00", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)
    s = re.sub(r"(?<![\w*])_(?!\s)(.+?)(?<!\s)_(?![\w])", r"<em>\1</em>", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r'(?<![">])(https?://[^\s<]+[^\s<.,;)])', r'<a href="\1">\1</a>', s)
    s = re.sub(r"(<a .*?</a>)|(?:\(\d\d\) ?)?\b\d{4,5}-\d{4}\b", lambda m: m[1] or f'<span class="tel">{m[0]}</span>', s)
    return re.sub("\x00", lambda _: f"<code{' style=white-space:normal' if len(codigos[0]) > 20 else ''}>{codigos.pop(0)}</code>", s)


def celulas(linha):
    return [c.strip() for c in re.split(r"(?<!\\)\|", linha.strip().strip("|"))]


N_DE_M = re.compile(r"(\d+) de (\d+)")


def tabela(linhas):
    cab, *resto = [celulas(x) for x in linhas if not re.fullmatch(r"[\s|:\-]+", x)]
    n = max(map(len, [cab, *resto]))
    cab, *resto = [l + [""] * (n - len(l)) for l in [cab, *resto]]
    # a raiz do tamanho médio do texto equilibra a altura das linhas sem espremer a coluna curta
    peso = [max(1, len(cab[i]), sum(len(r[i]) for r in resto) / max(1, len(resto))) ** .5 for i in range(n)]

    def celula(i, c):
        m = N_DE_M.fullmatch(c)
        corpo = f'<span class="dif">{c}</span>' if m and m[1] != m[2] else inline(c)
        return f'<td{" class=n" if m else ""}{nome(i)}>{corpo}</td>'

    # no celular a linha vira um bloco, e do terceiro campo em diante o nome da coluna vai junto
    nome = lambda i: ' data-c="%s"' % html.escape(re.sub(r"[`*]", "", cab[i])) if i > 1 else ""
    direita = lambda i: " class=n" if resto and all(N_DE_M.fullmatch(r[i]) for r in resto) else ""
    th = "".join(f'<th scope="col"{direita(i)} style="width:{100 * peso[i] / sum(peso):.0f}%">{inline(c)}</th>' for i, c in enumerate(cab))
    trs = "".join(f'<tr><th scope="row">{inline(r[0])}</th>'
                  + "".join(celula(i, r[i]) for i in range(1, n)) + "</tr>" for r in resto)
    # tabela longa não cabe numa página: divide-se por linha, com o cabeçalho repetido
    curta = " curta" if len(resto) <= 10 else ""
    frase = " frase" if sum(len(r[0]) for r in resto) > 50 * len(resto) else ""  # em negrito, só o nome da linha, não uma frase
    return f'<table class="tb{curta}{frase}"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>'


ITEM = re.compile(r"\s*([-*]|\d+\.)\s+")


def lista(linhas):
    """Lista Markdown (com subníveis por indentação) -> (html, é_árvore)."""
    itens = []
    for l in linhas:
        m = re.match(r"(\s*)([-*]|\d+\.)\s+(.*)", l)
        if m:
            itens.append([len(m[1].expandtabs(2)) // 2, m[2][:-1], m[3]])  # nível, número ("" se não numerado), texto
        elif itens:
            itens[-1][2] += " " + l.strip()
    # Menu: a maior parte dos ramos leva a um "→ Destino", e há subnível ou opção numerada. Seta solta num texto não faz menu.
    ramos = []
    for nivel, _, texto in itens:
        if nivel <= itens[0][0]:
            ramos.append("")
        ramos[-1] += texto
    if ramos and 2 * sum("→" in r for r in ramos) >= len(ramos) and (len(ramos) < len(itens) or re.match(r"\d+ ·", itens[0][2])):
        return cartoes(itens), True

    def bloco(i, nivel):
        num = itens[i][1]
        tag = "ol" if num else "ul"
        out = f"<{tag}>" if num in ("", "1") else f'<ol start="{num}">'
        while i < len(itens) and itens[i][0] >= nivel:
            out += "<li>" + inline(itens[i][2])
            i += 1
            if i < len(itens) and itens[i][0] > nivel:
                sub, i = bloco(i, itens[i][0])
                out += sub
            out += "</li>"
        return out + f"</{tag}>", i

    return (bloco(0, itens[0][0])[0] if itens else ""), False


def cartoes(itens):
    """Árvore -> um bloco por item de primeiro nível.

    Ramo cujas folhas terminam todas no mesmo destino: uma linha com o destino, e as opções abaixo dele numa grade
    numerada. Ramo com destinos diferentes: uma linha por opção, cada uma com o seu destino."""
    raiz = {"rotulo": "", "dest": None, "filhos": []}
    pilha = [(-1, raiz)]
    for nivel, num, texto in itens:
        texto = f"{num} · {texto}" if num else texto
        m = re.search(r"\s*→\s*([^→]+)$", texto)
        no = {"rotulo": (texto[:m.start()] if m else texto).strip(), "dest": m[1].strip() if m else None, "filhos": []}
        while pilha[-1][0] >= nivel:
            pilha.pop()
        pilha[-1][1]["filhos"].append(no)
        pilha.append((nivel, no))

    def destinos(no, herdado):
        d = no["dest"] or herdado
        return {d} if not no["filhos"] else set().union(*(destinos(f, d) for f in no["filhos"]))

    def partes(rotulo):
        """'2 · Nome (nota)' -> número e nome, com a nota em texto secundário."""
        m = re.match(r"(\d+)\s*[·.\-]\s*(.*)", rotulo)
        num, nome = (m[1], m[2]) if m else ("", rotulo)
        n = re.match(r"(.*?)\s*(\([^)]*\))$", nome)
        nome, nota = (n[1], n[2]) if n else (nome, "")
        return f"<b>{num}</b><span>{inline(nome)}" + (f' <span class="nota">{inline(nota)}</span>' if nota else ""), "</span>"

    def grade(filhos):
        out = ""
        for f in filhos:
            nome, fim = partes(f["rotulo"])
            out += f'<li{" class=tem" if f["filhos"] else ""}>{nome}{grade(f["filhos"])}{fim}</li>'
        return f'<ol class="grade">{out}</ol>' if out else ""

    def opcao(no, herdado=None, classe="op"):
        ds = destinos(no, herdado)
        linha = "".join(partes(no["rotulo"]))
        if len(ds) > 1:
            dentro = "<ul>" + "".join(opcao(f, no["dest"] or herdado) for f in no["filhos"]) + "</ul>"
        else:
            d, dentro = ds.pop(), grade(no["filhos"])
            linha += f'<span class="dest {"fim" if "encerra" in d.lower() else "vai"}"><span class="vo">Destino: </span>{inline(d)}</span>' if d else ""
        return f'<li class="{classe}"><div class="lin">{linha}</div>{dentro}</li>'

    return ('<p class="leg" aria-hidden="true"><span class="vai">encaminha à equipe indicada</span> <span class="fim">o agente resolve e encerra</span></p>'
            f'<ul class="cards">{"".join(opcao(f, classe="card") for f in raiz["filhos"])}</ul>')


def blocos(linhas):
    """Markdown de corpo (sem # e ##) -> HTML."""
    out, i = [], 0
    while i < len(linhas):
        l = linhas[i]
        if not l.strip() or re.fullmatch(r"\s*-{3,}\s*", l):
            i += 1
        elif l.startswith("```"):
            j = i + 1
            while j < len(linhas) and not linhas[j].startswith("```"):
                j += 1
            corpo = html.escape("\n".join(linhas[i + 1:j]), quote=False)
            # é mensagem de WhatsApp: um asterisco de cada lado é negrito
            out.append("<pre>" + re.sub(r"\*(?!\s)([^*\n]+)(?<!\s)\*", r"<b>\1</b>", corpo) + "</pre>")
            i = j + 1
        elif l.lstrip().startswith("|"):
            j = i
            while j < len(linhas) and linhas[j].lstrip().startswith("|"):
                j += 1
            out.append(tabela(linhas[i:j]))
            i = j
        elif ITEM.match(l):
            def segue(j):
                """A linha j ainda é da lista? Depois de uma linha em branco, só texto recuado ou item do mesmo tipo."""
                p = next((x for x in linhas[j:] if x.strip()), "")
                m = ITEM.match(p)
                return p.startswith("  ") or m and (linhas[j].strip() or m[1][0].isdigit() == ITEM.match(l)[1][0].isdigit())
            j = i + 1
            while j < len(linhas) and segue(j):
                j += 1
            out.append(lista([x for x in linhas[i:j] if x.strip()])[0])
            i = j
        else:
            j = i
            while j < len(linhas) and linhas[j].strip() and not re.match(r"\s*(?:(?:[-*]|1\.)\s|\||```|#)", linhas[j]):
                j += 1
            j = max(j, i + 1)
            texto = " ".join(x.strip() for x in linhas[i:j]).lstrip("> ")
            total = re.search(r"(\d+) de (\d+) conversas como esperado", texto)
            if re.fullmatch(r"\*[^*].*[^*]\*", texto) and (not out or "class=\"total" in out[-1]):
                out.append(f'<p class="esc">{inline(texto[1:-1])}</p>')
            elif total:
                out.append(f'<p class="total{"" if total[1] == total[2] else " dif"}">{inline(texto)}</p>')
            else:
                out.append(f"<p>{inline(texto)}</p>")
            i = j
    return "".join(out)


LISTA = {"o agente cobre": "sim", "o agente não faz": "nao"}


def secao(titulo, linhas, n):
    """Seção -> (é_anexo, link da barra lateral, html)."""
    m = re.match(r"(?:(\d+)\s*[.·]\s*|Anexo\s+(\w+)\s*[—–-]\s*)?(.*)", titulo)
    partes = [("", [])]
    for l in linhas:
        if re.match("####* ", l):
            partes.append((l.lstrip("# ").strip(), []))
        else:
            partes[-1][1].append(l)
    grupos = []
    for t, c in partes[1:]:
        corpo, sinal = blocos(c), LISTA.get(t.lower())
        grupos.append(f"<h3>{inline(t)}</h3>" + (corpo.replace("<ul>", f'<ul class="{sinal}">', 1) if sinal else corpo))
    if len(grupos) == 2 and not any("<table" in g for g in grupos):
        grupos = ['<div class="cols">', *(f"<div>{g}</div>" for g in grupos), "</div>"]
    num = f"{int(m[1])}. " if m[1] else f"<span>Anexo {m[2]}</span> " if m[2] else ""
    link = (f"{int(m[1])}. " if m[1] else f"{m[2]}. " if m[2] else "") + html.escape(re.sub(r"[`*]", "", m[3]), quote=False)
    return bool(m[2]), f'<a href="#s{n}">{link}</a>', f'<section id="s{n}"><h2>{num}{inline(m[3])}</h2>{blocos(partes[0][1])}{"".join(grupos)}</section>'


# marca na barra lateral a seção que está no alto da tela
SCRIPT = """const o=new IntersectionObserver(v=>v.forEach(e=>{const a=document.querySelector(`nav a[href="#${e.target.id}"]`);
e.isIntersecting?a.setAttribute("aria-current","true"):a.removeAttribute("aria-current")}),{rootMargin:"-10% 0px -90% 0px"});
document.querySelectorAll("section").forEach(s=>o.observe(s))"""


def converter(md):
    linhas = md.splitlines()
    titulo = next((l[2:].strip() for l in linhas if l.startswith("# ")), "Relatório")
    inicio = next((i for i, l in enumerate(linhas) if re.match("###* ", l)), len(linhas))
    campos, sub = {}, []
    for l in linhas[:inicio]:
        if l.lstrip().startswith("|") and not re.fullmatch(r"[\s|:\-]+", l):
            c = celulas(l)
            if len(c) >= 2 and c[0].lower() != "campo":
                k, v = c[0].strip("*").split(" · "), c[1].split(" · ")
                campos.update(zip(k, v) if len(k) == len(v) else [(" · ".join(k), c[1])])
        elif l.strip("-> ") and not l.startswith("#") and not l.lstrip().startswith("|"):
            sub.append(l.strip("> "))
    cliente = campos.get("Cliente", "")
    nome, _, agente = titulo.partition(" — ")
    teste = "".join(f"<dt>{k}</dt><dd>{inline(campos.pop(k))}</dd>" for k in ("Atalho de teste", "Canal de teste") if k in campos)
    # no painel, o endereço vai sem "https://" e se parte depois de uma barra; o atalho, depois de um "_"
    teste = re.sub(r">(?:https?://)?([^<]+)</(a|code)>", lambda m: ">" + re.sub("([/_])", r"\1<wbr>", m[1]) + f"</{m[2]}>", teste)
    ficha = "".join(f"<div><dt>{inline(k)}</dt><dd>{inline(v)}</dd></div>" for k, v in campos.items())
    marca = os.environ.get("RELATORIO_MARCA", "")  # vazia por padrão
    marca = f'<p class="marca">{html.escape(marca)}</p>' if marca else ""
    capa = (f'<div class="capa">{marca}<div><h1>{inline(nome)}</h1>' + (f"<p>{inline(agente)}</p>" if agente else "") + "</div>"
            + (f"<dl>{teste}</dl>" if teste else "") + "</div>" + (f'<dl class="ficha">{ficha}</dl>' if ficha else "")
            + (f"<p>{inline(' '.join(sub))}</p>" if sub else ""))
    secoes, fecho = [], ""
    for l in linhas[inicio:]:
        if l.startswith("## ") or not secoes:
            secoes.append((l.lstrip("# ").strip(), []))
        elif l.startswith("Elaborado por"):
            fecho = f"<p class=ft>{inline(l.strip())}</p>"
        else:
            secoes[-1][1].append(l)
    nav = corpo = ""
    for n, (t, c) in enumerate(secoes, 1):
        anexo, link, bloco = secao(t, c, n)
        nav += ("<p>Anexos</p>" if anexo and "<p>Anexos</p>" not in nav else "") + link
        corpo += bloco
    corpo = corpo[:-len("</section>")] + fecho + "</section>" if corpo else fecho  # o fecho acompanha a última seção
    aba = html.escape(re.sub(r"[`*]", "", titulo + (f" — {cliente}" if cliente else "")), quote=False)
    return (f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>{aba}</title><style>{fonte()}{CSS}{pagina_css(nome, agente, cliente)}</style></head><body>"
            f'<nav id="secoes" popover aria-label="Seções do relatório" onclick="this.hidePopover()">{marca}{nav}</nav>'
            f'<main><div class="barra"><button class="menu" popovertarget="secoes">Seções</button><button class="imprimir" onclick="print()">Imprimir</button></div>'
            f"<header>{capa}</header>{corpo}</main><script>{SCRIPT}</script></body></html>")


def fonte():
    f = Path(__file__).with_name("inter-latin.woff2")
    if not f.exists():
        return ""
    return ("@font-face{font-family:Inter;font-weight:100 900;src:url(data:font/woff2;base64,"
            + base64.b64encode(f.read_bytes()).decode() + ') format("woff2")}')


def pagina_css(nome, agente, cliente):
    """Página do PDF: o painel azul encosta na borda da primeira, e o rodapé traz o nome do documento e "Página N de M"."""
    texto = ", ".join(x for x in (nome, agente, cliente) if x).replace(", Agente virtual", ", agente virtual")
    texto = re.sub(r"[`*]", "", texto).replace("\\", "").replace('"', "'")
    comum = "padding-top:5mm;vertical-align:top;font:400 10pt Inter,sans-serif;color:#6C6C70"
    return (f'@page{{size:A4;margin:17mm 0 20mm;@bottom-left{{content:"{texto}";padding-left:17mm;{comum}}}'
            f'@bottom-right{{content:"Página " counter(page) " de " counter(pages);padding-right:17mm;white-space:nowrap;{comum}}}}}@page:first{{margin-top:0}}')


def navegador():
    if os.environ.get("RELATORIO_NAVEGADOR"):
        return os.environ["RELATORIO_NAVEGADOR"]
    for nome in ("msedge", "chrome", "google-chrome", "chromium", "chromium-browser"):
        if shutil.which(nome):
            return shutil.which(nome)
    for p in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"):
        if os.path.exists(p):
            return p
    return None


def pdf(html_path, pdf_path):
    b = navegador()
    if not b:
        return "PDF não gerado: nenhum navegador Edge/Chrome encontrado. Abra o HTML e use Imprimir > Salvar como PDF."
    pdf_path = pdf_path.resolve()
    pdf_path.unlink(missing_ok=True)
    # Perfil temporário: sem ele, o comando se anexa ao navegador já aberto e não imprime.
    perfil = tempfile.mkdtemp(prefix="relatorio-pdf-")
    subprocess.run([b, "--headless=new", "--disable-gpu", "--no-first-run", "--no-pdf-header-footer",
                    f"--user-data-dir={perfil}", f"--print-to-pdf={pdf_path}", html_path.resolve().as_uri()],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    for _ in range(60):  # o Edge devolve o controle antes de terminar de gravar
        if pdf_path.exists() and pdf_path.stat().st_size:
            break
        time.sleep(0.5)
    shutil.rmtree(perfil, ignore_errors=True)
    return f"PDF: {pdf_path}" if pdf_path.exists() and pdf_path.stat().st_size else "PDF não gerado: o navegador não produziu o arquivo."


def _teste():
    # capa: título e agente em linhas próprias; atalho e canal no painel; o resto na ficha, com "Data · Revisão" em dois campos
    topo = ("# Relatório de homologação — Agente virtual Lia\n\n| Campo | Conteúdo |\n| :--- | :--- |\n| **Cliente** | Clínica X |\n"
            "| **Atalho de teste** | `@lia` |\n| **Canal de teste** | WhatsApp |\n| **Data · Revisão** | 01/02/2026 · v1 |\n\n")
    doc = converter(topo + "## 1. Resumo\n\ntexto\n\n## 2 · Veredito\n\nx\n\n## Anexo A — Menu\n\n- a\n  - b → Fila\n\nElaborado por Y.")
    painel, ficha = doc.split('<div class="capa">')[1].split("</header>")[0].split('<dl class="ficha">')
    assert "<h1>Relatório de homologação</h1><p>Agente virtual Lia</p>" in painel, painel
    assert "<code>@lia</code>" in painel and "WhatsApp" in painel and "@lia" not in ficha and "WhatsApp" not in ficha, ficha
    assert all(f"<dt>{a}</dt><dd>{b}</dd>" in ficha for a, b in (("Cliente", "Clínica X"), ("Data", "01/02/2026"), ("Revisão", "v1"))), ficha
    assert "<dl" not in converter("# T\n\n## 1. A\n\nx"), "sem dados na capa, não sobra quadro vazio"
    assert "<h1>Agente Lia liberado</h1></div>" in converter("# Agente Lia liberado\n\n## 1. A\n\nx"), "título sem travessão fica inteiro"
    # canal que é endereço: no painel vai sem "https://" e só se parte depois de uma barra; o link segue inteiro
    r = converter("# T\n\n| Campo | Conteúdo |\n| --- | --- |\n| **Canal de teste** | Webchat (https://chat.exemplo.com/ab1/) |")
    assert '<dd>Webchat (<a href="https://chat.exemplo.com/ab1/">chat.exemplo.com/<wbr>ab1/<wbr></a>)</dd>' in r, r
    # o atalho comprido se parte depois de um "_", em vez de sair do painel
    assert "<code>@lia_<wbr>teste</code>" in converter("# T\n\n| Campo | Conteúdo |\n| --- | --- |\n| **Atalho de teste** | `@lia_teste` |")
    assert "<p>Nota: x</p></header>" in converter("# T\n\n> Nota: x\n\n---\n\n## 1. A\n\ny"), "citação e fio não entram como texto"
    # subtítulo antes da primeira seção: o que vem nele não é dado da capa
    r = converter(topo + "### Histórico\n\n| Revisão | Data | Alterações |\n| --- | --- | --- |\n| v1 | hoje | Emissão |\n\n---\n\n## 2. Escopo\n\nx")
    assert "Emissão" in r and "<dt>v1</dt>" not in r and '<section id="s1"><h2>Histórico</h2>' in r and '<section id="s2"><h2>2. Escopo</h2>' in r, r
    # título de quarto nível em diante vale como subtítulo, e não aparece com os "#" na página
    r = converter("# T\n\n#### X\n\ny\n\n## 1. A\n\n#### B\n\nz")
    assert "<h2>X</h2><p>y</p>" in r and "<h3>B</h3><p>z</p>" in r, r
    # a marca só aparece quando a variável de ambiente a define
    antes = os.environ.pop("RELATORIO_MARCA", None)
    assert 'class="marca"' not in converter(topo)
    os.environ["RELATORIO_MARCA"] = "A & B"
    assert '<p class="marca">A &amp; B</p>' in converter(topo)
    os.environ.pop("RELATORIO_MARCA") if antes is None else os.environ.update(RELATORIO_MARCA=antes)
    # seções: o número faz parte do título, e a barra lateral tem um link para cada uma, com os anexos em grupo próprio
    assert '<section id="s1"><h2>1. Resumo</h2>' in doc and '<section id="s2"><h2>2. Veredito</h2>' in doc and '<section id="s3"><h2><span>Anexo A</span> Menu</h2>' in doc, doc
    assert '<a href="#s1">1. Resumo</a><a href="#s2">2. Veredito</a><p>Anexos</p><a href="#s3">A. Menu</a>' in doc, doc
    assert "<p class=ft>Elaborado por Y.</p></section></main>" in doc, "o fecho acompanha a última seção"
    # rodapé do PDF e fonte embutida: o documento sai igual em qualquer computador
    assert 'content:"Relatório de homologação, agente virtual Lia, Clínica X"' in doc and "counter(pages)" in doc and "font/woff2;base64," in doc
    # o que o agente cobre e o que não faz: lado a lado, cada lista com o seu sinal; tabela não cabe em meia página
    r = converter("# R\n\n## 1. Resumo\n\n### O agente cobre\n\n- a\n\n### O agente não faz\n\n- b")
    assert '<div class="cols">' in r and '<ul class="sim"><li>a</li></ul>' in r and '<ul class="nao"><li>b</li></ul>' in r, r
    assert 'class="cols"' not in converter("# R\n\n## 1. A\n\n### X\n\n| a |\n| --- |\n| 1 |\n\n### Y\n\n- b")
    # tabela: a primeira célula dá nome à linha, a largura acompanha o texto e, do terceiro campo em diante, o celular repete o cabeçalho
    t = blocos(["| Demanda | O que faz | Destino |", "| --- | --- | --- |", "| Exame | " + "x " * 60 + "| Central |"])
    larg = [int(x) for x in re.findall(r"width:(\d+)%", t)]
    assert '<th scope="row">Exame</th>' in t and '<td data-c="Destino">Central</td>' in t and t.count("data-c") == 1, t
    assert 98 <= sum(larg) <= 102 and larg[1] > larg[0] > larg[2] - 5, larg
    # primeira coluna com frases não vai em negrito; um nome comprido no meio de nomes curtos não muda a tabela
    prim = lambda *n: blocos(["| a | b |", "| --- | --- |"] + [f"| {'x' * k} | y |" for k in n])
    assert 'class="tb curta frase"' in prim(55, 60) and "frase" not in prim(20, 30, 64), prim(20, 30, 64)
    t = blocos(["| a | b |", "| --- | --- |", "| 1 | 2 | sobra |", "| só um |"])
    assert "sobra" in t and "só um" in t and t.count("<tr>") == 3, t
    # resultado dos testes: alinhado à direita, com destaque no que não bateu; o destaque fica dentro da célula, porque no celular
    # o ::before da célula é o nome da coluna
    r = blocos(["| Situação | O que fez | Como esperado |", "| --- | --- | --- |", "| a | x | 3 de 3 |", "| b | x | 2 de 3 |", "| 2 de 3 vezes | x | 12 de 12 |"])
    assert '<td class=n data-c="Como esperado">3 de 3</td>' in r and '<td class=n data-c="Como esperado"><span class="dif">2 de 3</span></td>' in r, r
    assert '<th scope="row">2 de 3 vezes</th>' in r and 'scope="col" class=n' in r, r
    total = "2 situações, três conversas em cada: %s conversas como esperado."
    assert '<p class="total">2 situações' in blocos([total % "6 de 6"]) and '<p class="total dif">2 situações' in blocos([total % "5 de 6"])
    # nota em itálico: parágrafo inteiro, no começo da seção ou logo depois do total
    assert blocos([total % "6 de 6", "", "*Conversas", "simuladas.*"]).endswith('<p class="esc">Conversas simuladas.</p>')
    assert blocos(["*Escopo: x.*", "", "texto *não* escopo"]) == '<p class="esc">Escopo: x.</p><p>texto <em>não</em> escopo</p>'
    # tabela curta não se parte entre páginas; a longa se divide por linha, com o cabeçalho repetido
    linhas = lambda n: blocos(["| a |", "| --- |"] + ["| x |"] * n)
    assert 'class="tb curta"' in linhas(10) and 'class="tb"' in linhas(11), linhas(11)
    # menu: um bloco por opção principal; o destino fica no nível mais alto em que vale para todos os ramos abaixo
    h, arv = lista(["- 1 · A", "  - 1 · B → Fila X", "- 2 · C → Chat"])
    assert arv and h.count('<li class="card">') == 2 and h.count("Fila X") == 1 and '<span class="dest vai"><span class="vo">Destino: </span>Chat</span>' in h, h
    h, _ = lista(["- 4 · Central", "  - 1 · Paciente (nota)", "    - 1 · Atestado → Orientação; encerra",
                  "    - 2 · Demais → Atendimento", "  - 2 · Social → Atendimento", "    - 1 · Cliente", "    - 2 · Colab"])
    assert h.count('class="card"') == 1 and h.count('class="op"') == 4 and h.count('class="grade"') == 1, h
    assert '<span class="nota">(nota)</span>' in h and '<span class="dest fim"><span class="vo">Destino: </span>Orientação; encerra</span>' in h and "·" not in h, h
    assert h.count("Destino: </span>Atendimento</span>") == 2 and '<li><b>1</b><span>Cliente</span></li>' in h, h
    # menu de um nível só também é menu; seta solta num texto, ou lista de equivalências, não é
    assert lista(["- 1 · A → X", "- 2 · B → Y; encerra"])[1] and not lista(['- "Eco" → Ecocardiograma', '- "Raio X" → Radiografia'])[1]
    h, arv = lista(["- a", "  - x → y", "- b", "  - c", "- d"])
    assert not arv and "x → y" in h, h
    assert lista(["1. um", "2. dois"])[0].startswith("<ol>")
    # linha em branco entre itens não encerra a lista; o que vem depois de um texto segue a numeração; marcador diferente é outra lista
    assert blocos(["- a", "", "- b", "  mais", "", "1. c"]) == "<ul><li>a</li><li>b mais</li></ul><ol><li>c</li></ol>", blocos(["- a", "", "- b", "  mais", "", "1. c"])
    assert blocos(["1. a", "", "   mais", "", "2. b", "", "texto", "", "3. c"]) == '<ol><li>a mais</li><li>b</li></ol><p>texto</p><ol start="3"><li>c</li></ol>'
    assert blocos(["- 1 · A", "  - 1 · B → X", "", "- 2 · C → Y; encerra"]).count('class="card"') == 2
    assert "<b>4</b><span>A</span>" in blocos(["4. A", "   - 1 · B → X"]), "a opção escrita como item numerado mantém o número"
    # número no começo de uma linha do parágrafo é texto, não uma lista
    assert blocos(["Orienta a ligar para o", "192. Depois encerra."]) == "<p>Orienta a ligar para o 192. Depois encerra.</p>"
    assert lista(["1. passo", "   - detalhe"]) == ("<ol><li>passo<ul><li>detalhe</li></ul></li></ol>", False)
    assert inline("`__IA_X__` e _y_") == "<code>__IA_X__</code> e <em>y</em>", inline("`__IA_X__` e _y_")
    # comando curto não se parte no fim da linha; o comprido precisa se partir, senão estoura o celular e encolhe o PDF inteiro
    assert "normal" in inline("`" + "x" * 21 + "`") and "normal" not in inline("`/sair`")
    # telefone não se parte no fim da linha; o número do chamado não é telefone, nem o trecho parecido dentro de um endereço
    assert inline("ligue (11) 90000-0000 hoje") == 'ligue <span class="tel">(11) 90000-0000</span> hoje' and "tel" not in inline("#0126-000001")
    assert inline("em https://x.com/a-2025-2026.pdf") == 'em <a href="https://x.com/a-2025-2026.pdf">https://x.com/a-2025-2026.pdf</a>'
    # texto do relatório nunca vira marcação
    assert inline("a **b** <i> & c \\| d") == "a <strong>b</strong> &lt;i&gt; &amp; c | d" and celulas("| a \\| b | c |") == ["a \\| b", "c"]
    m = blocos(["```", "*1* — Marcar *exame*", "2 * 3 * 4 <b>", "```"])
    assert "<b>1</b> — Marcar <b>exame</b>" in m and "2 * 3 * 4 &lt;b&gt;" in m, m
    ruins = ["Falha de get_convenios", "sem transbordo", "Transbordou", "registra pedido SIM", "resolvido = NAO", "não entrega o JSON", "grava `__IA_CPF__`",
             "O relatório não deve ser enviado", "corrigir antes do envio deste relatório", "conversas com o Haiku", "Simulado no Sonnet",
             "chama 10_realizar_agendamento", "- 1 · Exames → transbordo", "  - 2 · Consulta → Fila_Consultas", "conforme o agente.md"]
    assert [n for n, _ in internos("\n".join(ruins))] == list(range(1, len(ruins) + 1)), internos("\n".join(ruins))
    bons = ["Sim, a clínica atende", "Envie `@clinica_teste`", "veja https://site.com/a_b?c=d_e", "```", "Digite SIM", "```", "- 1 · SIM → Exames", "prova de função pulmonar",
            "pede a foto antes do envio do pedido", "Encerrado pelo agente, sem fila", "registra CPF não informado", "o _aviso_ e a **nota**"]
    assert not internos("\n".join(bons)), internos("\n".join(bons))
    # o que o usuário informou volta como ele escreveu, em qualquer ponto do documento
    capa = "# R\n\n| Campo | Conteúdo |\n| :--- | :--- |\n| **Atalho de teste** | `@x` |\n| **Chamado** | REQ_2026_001 |\n\n## 2. Como testar\n\n"
    assert not internos(capa + "Anexe ao chamado REQ_2026_001 ou envie a exames_lab@clinica.com.br."), internos(capa)
    assert internos(capa + "Falha de get_convenios") == [(10, "get_convenios")], internos(capa + "Falha de get_convenios")
    print("ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--teste"]:
        _teste()
        sys.exit()
    md_path = Path(sys.argv[1])
    html_path, pdf_path = md_path.with_suffix(".html"), md_path.with_suffix(".pdf")
    md = md_path.read_text(encoding="utf-8")
    html_path.write_text(converter(md), encoding="utf-8")
    print(f"HTML: {html_path}")
    print(pdf(html_path, pdf_path))
    for n, termo in internos(md):
        print(f'ATENÇÃO, linha {n}: "{termo}" não é termo do cliente. Reescreva a linha e converta de novo.')
