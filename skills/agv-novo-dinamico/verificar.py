# -*- coding: utf-8 -*-
"""Verificação mecânica de um agente virtual (agent-builder).

Uso:   python verificar.py <pasta do cliente>
Saída: uma linha por checagem — FALHA, OK ou INFO — e a medição do sempre-ativo.
Sai com código 1 se houver alguma FALHA.

Só biblioteca padrão. A medição de tokens usa `tiktoken` (o200k_base) se estiver instalado; sem ele,
imprime "não medido" — nunca uma estimativa.

O mesmo arquivo existe nas skills de criação, de auditoria e de correção. Ao alterar um, copie para os
outros: o teste de sincronia do repositório falha se divergirem.
"""
import io
import json
import os
import re
import sys
import unicodedata

SECOES_MANUAL = ("1. Objetivo da Função", "2. Condições de Execução")
ROTULOS_ANTIGOS = ("Descrição da Função", "Diretrizes de Prompt", "Exemplos Práticos")
DESPEDIDA = re.compile(
    r"(vou|irei) (te |lhe )?(transferir|encaminhar)|estou (te |lhe )?encaminhando|transferindo (você|voce)"
    r"|vou encerrar|até logo|ate logo|tenha um (ótimo|bom) dia", re.I)
FRASE_EXECUCAO = "Executar a função é uma ação"
FRASE_RECUSA = "Posso ajudar apenas com o atendimento"
TETO_SECAO1 = 950

CAMPOS_TELA = ("Nome", "Tipo", "Valor (Regex | Enum)", "Obrigatório", "Descrição")
TIPOS = ("string", "number", "enum")

resultados = []


def celulas(l):
    """Células de uma linha de tabela markdown; `\\|` é pipe literal dentro da célula."""
    return [c.strip().replace("\0", "|") for c in l.strip().replace("\\|", "\0").strip("|").split("|")]


def variaveis_declaradas(texto):
    """Nomes declarados no dicionário e o formato dele. Lê três formatos: tabela com os campos da tela (atual,
    desde 08/12/2026), blocos `### NOME` com `- Campo: valor` (27/11 a 08/12/2026) e tabela de quatro colunas
    com `Variável` (até 27/11/2026). Devolve (nomes, {nome: {campo: valor}}, formato)."""
    nomes, linhas, blocos, atual, cab, antiga = set(), {}, {}, None, None, False
    for l in texto.split("\n"):
        if l.startswith("|"):
            c = celulas(l)
            if "Valor (Regex | Enum)" in c:
                cab = c
                continue
            if "Variável" in l and "Regra de Validação" in l:
                antiga = True
                continue
            m = re.match(r"^`?_{0,2}([A-Z][A-Z0-9_]+?)_{0,2}`?$", c[0])
            if m and cab and len(c) == len(cab):
                linhas[m.group(1)] = dict(zip(cab, c))
                nomes.add(m.group(1))
            elif m and antiga:
                nomes.add(m.group(1))
            continue
        cab, antiga = None, False
        m = re.match(r"^###\s+`?_{0,2}([A-Z][A-Z0-9_]+?)_{0,2}`?\s*$", l)
        if m:
            atual = m.group(1)
            blocos[atual] = {}
            nomes.add(atual)
            continue
        if l.startswith("#"):
            atual = None
        m = atual and re.match(r"^\s*[-*]\s*([^:]+?):\s*(.*)$", l)
        if m:
            blocos[atual][m.group(1).strip()] = m.group(2).strip()
    # seções sem cadastro (devolvidas, globais) listam `- `NOME` — ...`: contam como declaradas
    for m in re.finditer(r"^\s*-\s*`_{0,2}([A-Z][A-Z0-9_]+?)_{0,2}`\s*[—–-]", texto, re.M):
        nomes.add(m.group(1))
    if linhas:
        return nomes, linhas, "tabela"
    blocos = {k: v for k, v in blocos.items() if v}
    return nomes, blocos, "blocos" if blocos else ("antiga" if nomes else None)


def reg(nivel, texto):
    resultados.append((nivel, texto))


def ler(p):
    return io.open(p, encoding="utf-8", errors="replace").read()


def sem_acento(t):
    """Tira acento sem mudar o comprimento, para a posição valer nos dois textos."""
    return "".join(unicodedata.normalize("NFD", c)[0] for c in t)


def secoes(texto):
    """{título: corpo} das seções `## ` de um markdown, fora de blocos de código."""
    out, atual, buf, cerca = {}, None, [], False
    for linha in texto.split("\n"):
        if linha.strip().startswith("```"):
            cerca = not cerca
        if not cerca and linha.startswith("## "):
            if atual is not None:
                out[atual] = "\n".join(buf)
            atual, buf = linha[3:].strip(), []
        elif atual is not None:
            buf.append(linha)
    if atual is not None:
        out[atual] = "\n".join(buf)
    return out


def tokens(texto):
    try:
        import tiktoken
    except ImportError:
        return None
    return len(tiktoken.get_encoding("o200k_base").encode(" ".join(texto.split())))


def esquema(texto, cadastro):
    """{função: JSON dos parâmetros}, pela coluna `Funções` do dicionário e pelos campos da tela."""
    props, obrig, cab = {}, {}, None
    for l in texto.split("\n"):
        c = celulas(l) if l.startswith("|") else []
        if "Funções" in c:
            cab = c
        elif not c:
            cab = None
        elif cab and len(c) == len(cab) and c[0].strip("`_ ") in cadastro:
            nome = c[0].strip("`_ ")
            campos = {k: v.strip("` ") for k, v in cadastro[nome].items()}
            for f, p in re.findall(r"`(\w+)`(?:\s*→\s*`(\w+)`)?", c[cab.index("Funções")]):
                d = {"type": "number" if campos.get("Tipo") == "number" else "string", "description": campos.get("Descrição", "")}
                if campos.get("Tipo") == "enum":
                    d["enum"] = [v.strip("` ") for v in campos.get("Valor (Regex | Enum)", "").split(",")]
                props.setdefault(f, {})[p or nome] = d
                if campos.get("Obrigatório") == "Sim":
                    obrig.setdefault(f, []).append(p or nome)
    return {f: json.dumps({"type": "function", "name": f, "parameters": {"type": "object", "properties": ps, "required": obrig.get(f, [])}},
                          ensure_ascii=False, separators=(",", ":")) for f, ps in props.items()}


def main(cli):
    agente_p = os.path.join(cli, "config", "agente.md")
    if not os.path.isfile(agente_p):
        print("FALHA  não achei config/agente.md em %s" % cli)
        return 1
    agente = ler(agente_p)
    corpo = agente[agente.find("## 1."):] if "## 1." in agente else agente
    dados = sorted(f for f in os.listdir(os.path.join(cli, "ferramentas", "dados"))
                   if f.endswith(".json")) if os.path.isdir(os.path.join(cli, "ferramentas", "dados")) else []
    base = bool(dados)
    print("Categoria: %s" % ("Base de conhecimento" if base else "Integrado"))

    # --- prompt
    sec = secoes(agente)
    n = len([s for s in sec if re.match(r"\d\.", s)])
    reg("OK" if n == 4 else "FALHA", "agente.md tem %d seções numeradas `##` (esperado 4)" % n)
    inicio = agente[:agente.find(corpo)].count("\n")
    linhas = [(inicio + i + 1, l) for i, l in enumerate(corpo.split("\n")) if re.search(r"(?<!\*)\*\*(?!\*)", l)]  # `***` é máscara de CPF
    # instrução que ENSINA o `**` (ex.: "destaque com **negrito**"), não o `**` usado na própria redação
    instrui = [n for n, l in linhas if re.search(r"`\*\*[^`]*\*\*`|\*\*(negrito|texto|destaque)\*\*", l, re.I) and not re.search(r"\bnunca\b|\bjamais\b|\bnão use\b", l, re.I)]
    if instrui:
        reg("FALHA", "instrução de destaque com `**` (WhatsApp mostra literal), linhas %s" % instrui[:10])
    elif linhas:
        reg("INFO", "%d linha(s) do prompt usam `**` como ênfase do próprio texto" % len(linhas))
    m = DESPEDIDA.search(corpo)
    reg(("FALHA" if base else "INFO") if m else "OK", "despedida ou aviso de transferência no prompt" + (": \"%s\"" % m.group(0) if m else ""))
    m = re.search(r"config/|ferramentas/|§\s?\d", corpo)
    reg("FALHA" if m else "OK", "caminho de arquivo ou número de seção no prompt" + (": \"%s\"" % m.group(0) if m else ""))
    m = re.search(r"</?[a-zA-Z_][a-zA-Z0-9_-]*>", corpo)
    reg("FALHA" if m else "OK", "tag XML estruturando o prompt" + (": %s" % m.group(0) if m else ""))

    # no Integrado, bloco ausente é INFO: há agente no formato anterior a eles, e a ausência se julga lendo
    ausente = "FALHA" if base else "INFO"
    diretrizes = next((v for k, v in sec.items() if k.startswith("2.")), "")
    primeiro = re.search(r"^###\s*(.+)$", diretrizes, re.M)
    if primeiro and "Regras Críticas" in primeiro.group(1):
        bloco = re.split(r"^###", diretrizes[primeiro.end():], flags=re.M)[0]
        itens = len(re.findall(r"^\s*(?:[-*]|\d+\.)\s", bloco, re.M))
        reg("OK" if 3 <= itens <= 5 else "FALHA", "Regras Críticas abre as Diretrizes com %d itens (esperado 3 a 5)" % itens)
    else:
        reg(ausente, "Regras Críticas não é o primeiro bloco das Diretrizes de Atendimento")
    reg("OK" if FRASE_EXECUCAO in corpo else ausente, "formulação literal de execução " + ("do transbordo" if base else "da função"))
    reg("OK" if re.search(r"^###.*Bordas", corpo, re.M) else ausente, "bloco Bordas")
    reg("OK" if "Formato da Resposta" in corpo else ausente, "bloco Formato da Resposta")
    reg("OK" if FRASE_RECUSA in corpo else "FALHA", "Proteção contra Manipulação com a frase literal de recusa")
    if base:
        obs = corpo.count("__IA_OBSERVACOES__")
        reg("OK" if obs == 1 else "FALHA", "__IA_OBSERVACOES__ citada %d vez(es) no prompt (esperado 1)" % obs)
    else:
        def afirma(padrao):  # a linha que proíbe não conta: "sem teto de 5 itens", "nunca em mensagem separada"
            return next((m for m in re.finditer(padrao, corpo, re.I) if not re.search(r"\b(nunca|jamais|sem|n[ãa]o)\b[^.;:\n]{0,20}$", corpo[:m.start(1)], re.I)), None)
        m = afirma(r"(até 5 (?:itens|opções|exames|horários|resultados|médicos)|teto de \d+ (?:itens|opções)|lista numerada, até \d+)")
        reg("FALHA" if m else "OK", "lista de retorno cortada (o padrão é mostrar todos os itens)" + (": \"%s\"" % m.group(0) if m else ""))
        m = afirma(r"(?:preparo|link|PDF)[^\n]{0,80}?(próxima mensagem|mensagem seguinte|mensagem separada)")
        reg("FALHA" if m else "OK", "preparo em mensagem separada (a plataforma envia uma por turno)" + (": \"%s\"" % m.group(0) if m else ""))

    # --- variáveis e card
    var_p, card_p = os.path.join(cli, "config", "variaveis.md"), os.path.join(cli, "config", "clienteinfo.json")
    declaradas, cadastro, funcoes = set(), {}, {}
    if os.path.isfile(var_p):
        variaveis = ler(var_p)
        declaradas, cadastro, formato = variaveis_declaradas(variaveis)
        funcoes = esquema(variaveis, cadastro)
        longos = dict(re.findall(r"^\*\*`?_{0,2}([A-Z][A-Z0-9_]+?)_{0,2}`?\*\*\s*\n+```[^\n]*\n(.*?)\n```", variaveis, re.M | re.S))
        for nome, campos in cadastro.items():
            falta = [c for c in CAMPOS_TELA if c not in campos]
            if falta:
                reg("FALHA", "variável %s sem os campos da tela %s" % (nome, falta))
                continue
            tipo, valor = campos["Tipo"].strip("` "), campos["Valor (Regex | Enum)"].strip("` ")
            if "Valores longos" in valor:
                if nome not in longos:
                    reg("FALHA", "variável %s aponta para Valores longos sem bloco **%s**" % (nome, nome))
                valor = longos.get(nome, "")
            if tipo not in TIPOS:
                reg("FALHA", "variável %s com Tipo \"%s\" (a tela aceita string, number e enum)" % (nome, tipo))
            elif tipo == "enum" and valor in ("", "—", "-"):
                reg("FALHA", "variável %s é enum sem valores" % nome)
            if campos["Obrigatório"].strip("` ") not in ("Sim", "Não"):
                reg("FALHA", "variável %s com Obrigatório \"%s\" (Sim ou Não)" % (nome, campos["Obrigatório"]))
        if formato == "tabela":
            reg("OK", "dicionário em tabela com os campos da tela: %d variáveis" % len(cadastro))
        elif formato == "blocos":
            reg("INFO", "dicionário em blocos (formato de 27/11 a 08/12/2026); o atual é tabela com os campos da tela")
        elif formato == "antiga":
            reg("INFO", "dicionário em tabela de quatro colunas (formato até 27/11/2026); o atual é tabela com os campos da tela")
        tel = [l.strip()[:90] for l in (corpo + "\n" + variaveis).split("\n") if re.search(r"telefone|celular", l, re.I) and not re.search(r"\bnunca\b|\bjamais\b|\bnão use\b|CONTATO", l, re.I)]
        if tel:
            reg("INFO", "menção a telefone — o do contato vem em __CONTATO__; confira se é outro: %s" % tel[:3])
    else:
        reg("FALHA", "config/variaveis.md não existe")
    if os.path.isfile(card_p):
        try:
            card = json.load(io.open(card_p, encoding="utf-8"))
            reg("OK", "clienteinfo.json é JSON válido")
            bruto = ler(card_p)
            no_card = {re.sub(r"^_+|_+$", "", t) for t in re.findall(r"__([A-Z][A-Z0-9_]+)__", bruto)}
            for bloco in (b for item in card for b in item.get("informacoes", [])):
                pares = bloco.get("informacoes", [])
                if len(pares) == 2 and len(pares[0]) != len(pares[1]):
                    reg("FALHA", "card desalinhado em \"%s\": %d rótulos para %d tokens" % (bloco.get("titulo"), len(pares[0]), len(pares[1])))
            sem_decl = sorted(no_card - declaradas - {"CONTATO"})
            reg("FALHA" if sem_decl else "OK", "token do card sem variável declarada" + (": %s" % sem_decl if sem_decl else ""))
            fora = sorted(declaradas - no_card)
            if fora and base:
                reg("FALHA", "variável declarada e ausente do card: %s" % fora)
        except ValueError as e:
            reg("FALHA", "clienteinfo.json inválido: %s" % e)

    # --- manuais
    man_dir = os.path.join(cli, "ferramentas", "manuais")
    manuais = sorted(f for f in os.listdir(man_dir) if f.endswith(".md")) if os.path.isdir(man_dir) else []
    sempre_ativo = [corpo]
    for f in manuais:
        t = ler(os.path.join(man_dir, f))
        s = secoes(t)
        titulos = list(s)
        normal = [re.sub(r"^\d\.\s*", "", x).lower() for x in titulos]
        if normal != [re.sub(r"^\d\.\s*", "", x).lower() for x in SECOES_MANUAL]:
            antigo = any(r in " ".join(titulos) for r in ROTULOS_ANTIGOS)
            reg("FALHA", "%s: seções %s (esperado as 2 com o nome do campo)%s" % (f, titulos, " — rótulo antigo, migrar" if antigo else ""))
        if re.search(r"FUNÇÃO:", t):
            reg("FALHA", "%s: cabeçalho `FUNÇÃO:` na §2, pago em todo turno" % f)
        if "Tool Specification" in t:
            reg("FALHA", "%s: seção de JSON Schema não deveria existir" % f)
        s1 = next((v for k, v in s.items() if k.startswith("1.")), "")
        s1 = re.sub(r"^-{3,}\s*$", "", s1, flags=re.M).strip()
        if len(s1) > TETO_SECAO1:
            reg("FALHA", "%s: Objetivo da Função com %d caracteres (teto %d)" % (f, len(s1), TETO_SECAO1))
        if re.search(r"</?[a-zA-Z_][a-zA-Z0-9_-]*>", t):
            reg("FALHA", "%s: tag XML" % f)
        if re.search(r"config/|ferramentas/|§\s?\d", t):
            reg("FALHA", "%s: caminho de arquivo ou número de seção" % f)
        s2 = next((v for k, v in s.items() if k.startswith("2.")), "")
        if not base and re.search(r"__[A-Z][A-Z0-9_]+__", s2) and "Pré-requisitos:" not in s2:
            reg("INFO", "%s: §2 sem a linha `Pré-requisitos:` (obrigatória em função com endpoint)" % f)
        sempre_ativo.append("\n".join(s.values()))

    # --- sobra de modelo: marca que só existe enquanto o agente está sendo escrito
    sobra = r"«|»|\[PERGUNTAR\]" + ("" if base else r"|\{(?!\")")
    for f, t in [("agente.md", corpo)] + [(f, ler(os.path.join(man_dir, f))) for f in manuais]:
        m = re.search(r"[^\n]{0,30}(%s)[^\n]{0,30}" % sobra, t)
        if m:
            reg("FALHA", "%s: marca do modelo que ficou no texto: \"%s\"" % (f, m.group(0).strip()))

    # --- sequência pós-gravação: no Animati, anexo e preparo são etapas obrigatórias do agente
    end_dir = os.path.join(cli, "ferramentas", "endpoints")
    endpoints = " ".join(ler(os.path.join(end_dir, f)) for f in os.listdir(end_dir)) if os.path.isdir(end_dir) else ""
    if "netpacs" in endpoints:
        print("Integração: Animati (netpacs)")
        variaveis_txt = ler(var_p) if os.path.isfile(var_p) else ""
        for nome in ("IA_ANEXO_STATUS", "IA_PREPARO_STATUS"):
            reg("OK" if nome in variaveis_txt else "FALHA", "%s declarada (status obrigatório no transbordo de concluído)" % nome)
        for etapa in ("anexar", "preparo"):
            achou = any(etapa in f.lower() for f in manuais)
            reg("OK" if achou else "FALHA", "manual da função de %s existe" % etapa)
    elif "clinux" in endpoints.lower():
        print("Integração: Clinux")
    preparo = [re.escape(f[:-3]) for f in manuais if "preparo" in f.lower()]
    if endpoints and preparo and any("anex" in f.lower() for f in manuais):
        sequencia = re.search(r"anex(ar|a_|o_)[^\n]{0,250}(%s|função de (buscar o )?preparo|buscar o preparo|→ (buscar )?(o )?preparo)" % "|".join(preparo), corpo, re.I)
        reg("OK" if sequencia else "FALHA", "prompt manda anexar e depois buscar o preparo, após a gravação")

    # --- dados
    for f in dados:
        p = os.path.join(cli, "ferramentas", "dados", f)
        try:
            json.load(io.open(p, encoding="utf-8"))
        except ValueError as e:
            reg("FALHA", "%s inválido: %s" % (f, e))
            continue
        t = ler(p)
        if re.search(r"\[\s*\]|\bnull\b", t):
            reg("FALHA", "%s: `[]` ou `null` — lido como \"nenhum\", use sentinela explícita" % f)

    # --- grafia da fila entre os arquivos do cliente (caixa e acento)
    if declaradas:
        for nome, campos in cadastro.items():
            if "FILA" not in nome or campos.get("Tipo", "").strip("` ") != "enum":
                continue
            textos = [(a, ler(os.path.join(r, a))) for sub in ("config", "ferramentas")
                      for r, _, fs in os.walk(os.path.join(cli, sub)) for a in fs if a.endswith((".md", ".json"))]
            for fila in (v.strip("` ") for v in campos.get("Valor (Regex | Enum)", "").split(",")):
                if not fila or fila == "—":
                    continue
                padrao = re.compile(r"(?<!\w)" + r"[ _-]".join(map(re.escape, re.split(r"[ _-]", sem_acento(fila)))) + r"(?!\w)", re.I)
                variantes = sorted({"%s em %s" % (x[m.start():m.end()], a) for a, x in textos
                                    for m in padrao.finditer(sem_acento(x)) if x[m.start():m.end()] != fila})
                if variantes:
                    reg("INFO", "fila \"%s\" aparece com outra grafia (pode ser palavra comum): %s" % (fila, variantes[:5]))

    neg = [l for l in corpo.split("\n") if re.search(r"n[ãa]o (realiza|atende|oferece)", l, re.I) and not re.search(r"\b(nunca|jamais)\b", l, re.I)]
    if neg:
        reg("INFO", "%d negativa(s) no prompt — cada uma precisa de lista de exclusão do cliente" % len(neg))

    for nivel, texto in resultados:
        print("%-5s  %s" % (nivel, texto))
    n = tokens("\n".join(sempre_ativo))
    print("Sempre-ativo (4 campos + 2 seções de %d manual(is), sem o schema): %s"
          % (len(manuais), "%d tokens o200k_base" % n if n is not None else "não medido (tiktoken ausente)"))
    if n is not None and funcoes:
        print("Total por turno, com os parâmetros de %d função(ões) pelo dicionário: %d tokens" % (len(funcoes), n + sum(map(tokens, funcoes.values()))))
    elif n is not None:
        print("Total por turno: não medido, porque o dicionário não liga os campos da tela às funções")
    return 1 if any(n == "FALHA" for n, _ in resultados) else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")  # console cp1252 não tem "→" nem "—"
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
