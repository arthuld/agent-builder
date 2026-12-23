"""Converte o relatório em Markdown para HTML no padrão visual Escallo e, havendo navegador, para PDF.

Uso:  python relatorio_html.py <relatorio.md>
Gera, ao lado do .md, o .html e o .pdf de mesmo nome, e aponta a linha com termo interno, que o cliente não deve ler.

Convenções de leitura do Markdown:
  # Título                         capa
  tabela "Campo | Conteúdo"        quadro de identificação da capa (a primeira tabela antes do primeiro ##)
  ## N. Título                     seção, com o número como rótulo
  ## Anexo A — Título              anexo
  ## Como testar / ## Veredito     seção em destaque
  *linha em itálico* logo após ##  escopo da seção, em cinza, presa ao título
  ### Subtítulo                    caixa; uma seção com exatamente duas caixas as põe lado a lado
  lista com subníveis e "→"        um cartão por item de primeiro nível; "→ Destino" no fim do item marca
                                   o destino (verde se contém "encerra", azul se encaminha); "N · " no
                                   início vira selo numerado e "(nota)" no fim vira texto secundário
  célula "N de M"                  etiqueta verde quando N = M, âmbar quando não
  Elaborado por ...                fecho do documento

No PDF: tabela de até 10 linhas, quadro e cartão do menu não se partem entre páginas; tabela maior se divide por linha,
com o cabeçalho repetido; o título acompanha o que vem depois dele; o rodapé traz o título do documento e "Página N de M".

A variável de ambiente RELATORIO_MARCA, se definida, aparece numa linha acima do título da capa.
"""
import html, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

CSS = """:root{--brand:#0066B3;--deep:#001D7E;--txt:#333;--txt2:#666;--mut:#999;--line:#CCC;--hair:rgba(15,15,40,.08);
--soft:#F1F2F5;--canvas:#FAFAFC;--infot:#D6E8FF;--font:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif}
*{box-sizing:border-box}html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;font:400 14px/1.5 var(--font);color:var(--txt);background:var(--canvas)}
.page{max-width:210mm;margin:24px auto;background:#fff;box-shadow:0 1px 2px rgba(15,15,40,.04),0 4px 16px rgba(15,15,40,.05)}
code{font:600 .92em ui-monospace,Consolas,monospace;background:var(--soft);padding:1px 5px;border-radius:4px;color:var(--deep)}
a{color:var(--brand)}table{border-collapse:collapse;width:100%;margin:0 0 10px}th,td{text-align:left;vertical-align:top}
.cover{padding:40px 40px 30px;border-top:8px solid var(--brand)}.brand{font-weight:700;letter-spacing:.18em;font-size:13px;color:var(--deep)}
.cover h1{font-size:30px;line-height:1.15;color:var(--deep);margin:28px 0 6px}.cover .sub{font-size:16px;color:var(--txt2);margin:0}
.kv{display:grid;grid-template-columns:repeat(3,1fr);margin:26px 0 0;border:1px solid var(--line);border-radius:12px;overflow:hidden}
.kv div{padding:10px 14px;border-right:1px solid var(--line);border-top:1px solid var(--line);margin-top:-1px}.kv div:nth-child(3n){border-right:0}
.kv b{display:block;font-size:11px;color:var(--txt2);text-transform:uppercase;letter-spacing:.06em;font-weight:600}
.sec{padding:8px 40px 16px}h2{font-size:17px;color:var(--deep);margin:32px 0 12px;display:flex;gap:10px;align-items:baseline}
h2 small{font-size:12px;color:var(--brand);font-weight:700;letter-spacing:.08em;white-space:nowrap}
.call{background:var(--infot);border-radius:12px;padding:16px 20px}.call table td{border-bottom:1px solid rgba(0,29,126,.08)}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:16px}.box{border:1px solid var(--hair);border-radius:12px;padding:16px;margin:0 0 16px}
.box h3{margin:0 0 6px;font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:var(--txt2)}.box p,.box li{font-size:13px}
.annex{border-top:1px dashed var(--line);margin-top:20px}
.tb th{background:var(--deep);color:#fff;font-size:11.5px;padding:8px 10px;text-transform:uppercase;letter-spacing:.04em}
.tb td{padding:8px 10px;border-bottom:1px solid var(--hair);font-size:12.5px}.call td{padding:6px 10px;font-size:13px}
pre{font:14px/1.55 var(--font);white-space:pre-wrap;background:var(--soft);border-radius:12px;padding:14px 16px;margin:0 0 10px}
p{margin:0 0 12px}ul,ol{padding-left:20px;margin:0 0 12px}li{margin:0 0 6px}
.leg{display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:12.5px;color:var(--txt2);margin:16px 0 12px}.leg .dest{margin-left:0}.leg .ok{margin-left:16px}
.card+.card{margin-top:12px}
.card{border:1px solid var(--line);border-radius:12px;overflow:hidden;background:#fff}
.hd{display:flex;align-items:center;gap:12px;padding:12px 16px;background:var(--soft);font-weight:700;color:var(--deep);font-size:15px}
.nb{flex:none;display:inline-flex;align-items:center;justify-content:center;width:26px;height:26px;border-radius:7px;background:var(--brand);color:#fff;font-size:13px}
.card>.op{padding:12px 16px;border-top:1px solid var(--hair)}
.op-hd{display:flex;align-items:flex-start;gap:10px;line-height:1.45}
.op-t{font-weight:600;color:var(--txt);padding-top:1px}.nota{font-weight:400;color:var(--txt2)}
.n{flex:none;display:inline-flex;align-items:center;justify-content:center;min-width:22px;height:22px;border-radius:6px;border:1px solid #B8D3EA;color:var(--brand);font-size:12px;font-weight:700;background:#fff}
.dest{display:inline-block;margin-left:auto;flex:none;max-width:46%;font-size:12px;line-height:1.35;font-weight:600;border-radius:6px;padding:3px 9px}
.fw{color:#00508C;background:#E3EEF8}.ok{color:#1A6B2E;background:#DCF1E1}.pt{color:#7A4A00;background:#FCEBCB}
td .dest{max-width:none;white-space:nowrap}
.painel{margin:10px 0 2px 32px;padding:10px 12px;background:var(--canvas);border:1px solid var(--hair);border-radius:8px}
.grade{list-style:none;margin:0;padding:0;columns:2 200px;column-gap:24px;font-size:13px}
.grade li{display:flex;gap:8px;align-items:flex-start;margin:0 0 6px;line-height:1.4;break-inside:avoid}.grade li.tem{column-span:all}
.grade .n{min-width:19px;height:19px;font-size:11px;border:0;background:#E3EEF8}
.grade .grade{columns:1;margin:6px 0 0;padding-left:12px;border-left:2px solid #D6E8FF}
.ramo{margin:8px 0 0 10px;padding-left:22px;border-left:2px solid #D6E8FF}
.ramo>.op{padding:8px 0}.ramo>.op+.op{border-top:1px dashed var(--hair)}
.ft{break-before:avoid;margin:26px 0 14px;color:var(--txt2);font-size:13px}.esc{color:var(--txt2);font-size:12.5px;font-style:italic;margin:-6px 0 12px}
thead{display:table-header-group}
@page{size:A4;margin:14mm 12mm 16mm}
@media print{body{background:#fff}.page{margin:0;box-shadow:none;max-width:none}.cover{padding:16px 12px 0}.cover h1{margin-top:12px}
.sec{padding:8px 12px 0}h2{margin-top:24px}li{margin-bottom:4px}.box{padding:12px 14px}.call{padding:12px 16px}.tb td,.call td{padding-top:6px;padding-bottom:6px}
p,tr,.curta,li,.box,.op,.hd,.call,.card,.kv,pre,.cols{break-inside:avoid}h2,h3,.esc,.hd:not(:last-child),.leg,p:has(+.tb){break-after:avoid}.annex{display:contents}}"""

DESTAQUE = ("como testar", "veredito")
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
    return re.sub("\x00", lambda _: f"<code>{codigos.pop(0)}</code>", s)


def celulas(linha):
    return [c.strip() for c in re.split(r"(?<!\\)\|", linha.strip().strip("|"))]


def celula(c):
    m = re.fullmatch(r"(\d+) de (\d+)", c)
    return f'<span class="dest {"ok" if m[1] == m[2] else "pt"}">{c}</span>' if m else inline(c)


def lista(linhas):
    """Lista Markdown (com subníveis por indentação) -> (html, é_árvore)."""
    itens = []
    for l in linhas:
        m = re.match(r"(\s*)([-*]|\d+\.)\s+(.*)", l)
        if m:
            itens.append([len(m[1].expandtabs(2)) // 2, m[2][0].isdigit(), m[3]])
        elif itens:
            itens[-1][2] += " " + l.strip()
    # Menu com destino: subníveis e ao menos um "→ Destino". Lista aninhada comum segue como lista.
    if any(n > 0 for n, _, _ in itens) and any("→" in t for _, _, t in itens):
        return cartoes(itens), True

    def bloco(i, nivel):
        tag = "ol" if itens[i][1] else "ul"
        out = f"<{tag}>"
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
    """Árvore -> um cartão por item de primeiro nível, com o destino de cada ramo numa etiqueta à direita.

    Ramo cujas folhas terminam todas no mesmo destino: uma linha com a etiqueta, e as opções abaixo dele numa
    grade numerada. Ramo com destinos diferentes: as opções se abrem penduradas numa linha guia, cada uma com
    a sua etiqueta."""
    raiz = {"rotulo": "", "dest": None, "filhos": []}
    pilha = [(-1, raiz)]
    for nivel, _, texto in itens:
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
        return num, inline(nome) + (f' <span class="nota">{inline(nota)}</span>' if nota else "")

    def etiqueta(d):
        if not d:
            return ""
        cls = "ok" if "encerra" in d.lower() else "fw"
        return f'<span class="dest {cls}">{inline(d)}</span>'

    def grade(filhos):
        out = []
        for f in filhos:
            num, nome = partes(f["rotulo"])
            sub = grade(f["filhos"]) if f["filhos"] else ""
            out.append(f'<li{" class=tem" if sub else ""}><span class="n">{num}</span><span>{nome}{sub}</span></li>')
        return f'<ol class="grade">{"".join(out)}</ol>'

    def opcao(no, herdado):
        d = no["dest"] or herdado
        ds = destinos(no, herdado)
        num, nome = partes(no["rotulo"])
        selo = f'<span class="n">{num}</span>' if num else ""
        if len(ds) <= 1:
            painel = f'<div class="painel">{grade(no["filhos"])}</div>' if no["filhos"] else ""
            return (f'<div class="op"><div class="op-hd">{selo}<span class="op-t">{nome}</span>'
                    f'{etiqueta(next(iter(ds)))}</div>{painel}</div>')
        ramo = "".join(opcao(f, d) for f in no["filhos"])
        return f'<div class="op"><div class="op-hd">{selo}<span class="op-t">{nome}</span></div><div class="ramo">{ramo}</div></div>'

    out = []
    for topo in raiz["filhos"]:
        num, nome = partes(topo["rotulo"])
        cab = f'<div class="hd">{f"<span class=nb>{num}</span>" if num else ""}<span>{nome}</span>'
        if not topo["filhos"]:
            out.append(f'<div class="card">{cab}{etiqueta(topo["dest"])}</div></div>')
            continue
        out.append(f'<div class="card">{cab}</div>{"".join(opcao(f, topo["dest"]) for f in topo["filhos"])}</div>')
    legenda = ('<p class="leg"><span class="dest fw">Azul</span> encaminha à equipe indicada '
               '<span class="dest ok">Verde</span> o agente resolve e encerra</p>')
    return f'{legenda}<div class="cards">{"".join(out)}</div>'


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
            cab, *resto = [celulas(x) for x in linhas[i:j] if not re.fullmatch(r"[\s|:\-]+", x)]
            th = "".join(f"<th>{inline(c)}</th>" for c in cab)
            tds = "".join("<tr>" + "".join(f"<td>{celula(c)}</td>" for c in r) + "</tr>" for r in resto)
            # tabela longa não cabe numa página: divide-se por linha, com o cabeçalho repetido
            out.append(f'<table class="tb{" curta" if len(resto) <= 10 else ""}"><thead><tr>{th}</tr></thead><tbody>{tds}</tbody></table>')
            i = j
        elif re.match(r"\s*([-*]|\d+\.)\s+", l):
            j = i
            while j < len(linhas) and linhas[j].strip() and (re.match(r"\s*([-*]|\d+\.)\s+", linhas[j]) or linhas[j].startswith("  ")):
                j += 1
            out.append(lista(linhas[i:j])[0])
            i = j
        else:
            j = i
            while j < len(linhas) and linhas[j].strip() and not re.match(r"\s*([-*]|\d+\.)\s+|\||```|#", linhas[j].lstrip()):
                j += 1
            j = max(j, i + 1)
            texto = " ".join(x.strip() for x in linhas[i:j]).lstrip("> ")
            # parágrafo inteiro em itálico logo no início da seção: linha de escopo
            esc = not out and re.fullmatch(r"\*[^*].*[^*]\*", texto)
            out.append(f'<p class="esc">{inline(texto[1:-1])}</p>' if esc else f"<p>{inline(texto)}</p>")
            i = j
    return "".join(out)


def secao(titulo, linhas):
    m = re.match(r"(?:(\d+)\s*[.·]\s*|(Anexo\s+\w+)\s*[—–-]\s*)?(.*)", titulo)
    rotulo = f"{int(m[1]):02d}" if m[1] else (m[2].upper() if m[2] else "")
    nome = m[3]
    partes, atual = [("", [])], None
    for l in linhas:
        if l.startswith("### "):
            partes.append((l[4:].strip(), []))
        else:
            partes[-1][1].append(l)
    corpo = blocos(partes[0][1])
    caixas = [f'<div class="box"><h3>{inline(t)}</h3>{blocos(c)}</div>' for t, c in partes[1:]]
    if len(caixas) == 2:
        corpo += f'<div class="cols">{"".join(caixas)}</div>'
    else:
        corpo += "".join(caixas)
    if nome.lower().startswith(DESTAQUE):
        corpo = f'<div class="call">{corpo}</div>'
    h2 = f'<h2>{f"<small>{html.escape(rotulo)}</small>" if rotulo else ""}{inline(nome)}</h2>'
    return f'<div class="annex">{h2}{corpo}</div>' if m[2] else h2 + corpo


def converter(md):
    linhas = md.splitlines()
    titulo = next((l[2:].strip() for l in linhas if l.startswith("# ")), "Relatório")
    inicio = next((i for i, l in enumerate(linhas) if l.startswith("## ")), len(linhas))
    capa = linhas[:inicio]
    ident, sub = {}, []
    for l in capa:
        if l.lstrip().startswith("|") and not re.fullmatch(r"[\s|:\-]+", l):
            c = celulas(l)
            if len(c) >= 2 and c[0].lower() not in ("campo",):
                ident[c[0].strip("*")] = c[1]
        elif l.strip() and not l.startswith("#") and not l.lstrip().startswith("|"):
            sub.append(l.strip())
    cliente = ident.pop("Cliente", "")  # vai para o subtítulo da capa
    kv = "".join(f"<div><b>{inline(k)}</b>{inline(v)}</div>" for k, v in ident.items())
    marca = os.environ.get("RELATORIO_MARCA", "")  # linha acima do título; vazia por padrão
    cabeca = (f'<div class="cover">{f"<div class=brand>{html.escape(marca)}</div>" if marca else ""}<h1>{inline(titulo)}</h1>'
              + (f'<p class="sub">{inline(cliente)}</p>' if cliente else "")
              + (f"<p>{inline(' '.join(sub))}</p>" if sub else "")
              + (f'<div class="kv">{kv}</div>' if kv else "") + "</div>")
    secoes, rodape, atual = [], "", None
    for l in linhas[inicio:]:
        if l.startswith("## "):
            atual = [l[3:].strip(), []]
            secoes.append(atual)
        elif l.startswith("Elaborado por"):
            rodape = l.strip()
        elif atual:
            atual[1].append(l)
    corpo = "".join(secao(t, c) for t, c in secoes)
    return (f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>{html.escape(titulo)}'
            f'{" — " + html.escape(cliente) if cliente else ""}</title><style>{CSS}{rodape_css(titulo, cliente)}</style></head><body>'
            f'<div class="page">{cabeca}<div class="sec">{corpo}'
            f'{f"<p class=ft>{inline(rodape)}</p>" if rodape else ""}</div></div></body></html>')


def rodape_css(titulo, cliente):
    """Rodapé de página do PDF: título (e cliente) à esquerda, "Página N de M" à direita."""
    texto = re.sub(r"[`*]", "", titulo + (f" · {cliente}" if cliente else "")).replace("\\", "").replace('"', "'")
    fonte = "font:9px var(--font);color:#999"
    return (f'@page{{@bottom-left{{content:"{texto}";{fonte}}}'
            f'@bottom-right{{content:"Página " counter(page) " de " counter(pages);{fonte}}}}}')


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
    h, arv = lista(["- 1 · A", "  - 1 · B → Fila X", "- 2 · C → Chat"])
    assert arv and h.count('class="card"') == 2 and "Fila X" in h and "Chat" in h, h
    # destino único: uma linha com grade de opções; ramo misto: opções penduradas, cada uma com a sua etiqueta
    h, _ = lista(["- 4 · Central", "  - 1 · Paciente (nota)", "    - 1 · Atestado → Orientação; encerra",
                  "    - 2 · Demais → Atendimento", "  - 2 · Social → Atendimento", "    - 1 · Cliente", "    - 2 · Colab"])
    assert h.count('class="ramo"') == 1 and h.count('class="grade"') == 1 and h.count('class="op"') == 4, h
    assert '<span class="nota">(nota)</span>' in h and "dest ok" in h and "·" not in h.split('class="cards"')[1], h
    assert lista(["1. um", "2. dois"])[0].startswith("<ol>")
    assert lista(["1. passo", "   - detalhe"]) == ("<ol><li>passo<ul><li>detalhe</li></ul></li></ol>", False)
    out = converter("# T\n\n| Campo | Conteúdo |\n| --- | --- |\n| **Cliente** | X |\n\n## 1. Resumo\n\ntexto\n\n"
                    "## Anexo A — Menu\n\n- a\n  - b → Fila\n\nElaborado por Y.")
    v = converter("## 2 · Veredito\n\nx")
    assert 'class="call"' in v and "<small>02</small>Veredito" in v, v
    assert "<small>01</small>" in out and 'class="annex"' in out and "<small>ANEXO A</small>" in out and "Elaborado por Y." in out
    assert 'class="sub">X<' in out and "<b>Cliente</b>" not in out
    t = converter("# R\n\n## 1. A\n\n*Escopo: x.*\n\n| a | b |\n| --- | --- |\n| 1 | 2 |\n\ntexto *não* escopo")
    assert '<p class="esc">Escopo: x.</p>' in t and "<thead><tr><th>a</th>" in t and "<tbody><tr><td>1" in t, t
    r = converter("# R\n\n## Anexo C — Testes\n\n| Situação | Como esperado |\n| --- | --- |\n| a | 3 de 3 |\n| b | 12 de 48 |\n| 2 de 3 vezes | c |")
    assert '<span class="dest ok">3 de 3</span>' in r and '<span class="dest pt">12 de 48</span>' in r and "<td>2 de 3 vezes</td>" in r, r
    # tabela curta não se parte entre páginas; a longa se divide por linha, com o cabeçalho repetido
    linhas = lambda n: blocos(["| a |", "| --- |"] + ["| x |"] * n)
    assert 'class="tb curta"' in linhas(10) and 'class="tb"' in linhas(11), linhas(11)
    assert out.endswith("<p class=ft>Elaborado por Y.</p></div></div></body></html>"), "o fecho acompanha a última seção"
    assert inline("`__IA_X__` e _y_") == "<code>__IA_X__</code> e <em>y</em>", inline("`__IA_X__` e _y_")
    assert '<p>texto <em>não</em> escopo</p>' in t and 'counter(pages)' in t, t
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
