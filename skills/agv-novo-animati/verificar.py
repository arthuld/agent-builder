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
DESPEDIDA = (  # quem dá continuidade ou entra em contato é a equipe: dito do paciente, não é aviso
    r"(?:vou|irei) (?:te |lhe )?(?:transferir|encaminhar)|estou (?:te |lhe )?encaminhando|(?:transferindo|encaminhando) voc[êe]"
    r"|voc[êe] ser[áa] (?:transferid|encaminhad)|vou encerrar|at[ée] logo|tenha um (?:ótimo|bom) dia|entraremos em contato"
    r"|\b(?:equipe|time|atendentes?|setor|central|unidade|recep[çc][ãa]o|cl[íi]nica|especialista|algu[ée]m)\b[^.\n]{0,40}"
    r" ((?:(?:vai|v[ãa]o|ir[áa]|ir[ãa]o) (?:dar|entrar)|(?:dar|entrar)(?:[áa]|[ãa]o)) (?:continuidade|sequ[êe]ncia|em contato))")
CORTE = (  # lista que não mostra tudo o que a função devolveu; "numa lista, no máximo 5" são os dados que o agente pede
    r"(?:até|no máximo|apenas) 5 (?:itens|opções|exames|horários|resultados|médicos)|teto de \d+ (?:itens|opções)"
    r"|\b(?:mostr|exib|list(?!a,)|apresent|ofere[cç])\w*[^.\n]{0,60}? ((?:até|no máximo) \*{0,2}\d+"
    r"(?![\d/h:%]|\*{0,2} (?:caracter|dado|palavra|linha|mensage|vez|dia|hora|min|m[êe]s|ano)))")
SEPARADA = r"(?:preparo|link|PDF)[^\n]{0,80}?(próxima mensagem|mensagem seguinte|mensagem separada)"
NEGA = r"\b(?:nunca|jamais|n[ãa]o|nem|sem)[\s*_]+"
DIZER = r"(?:escrev|di[zg]|anunci|envi|promet|avis|us[ae]|inform|mostr|exib|list|apresent|cort|limit|desped)\w*"
ORDEM = r"(?:(?:avis|inform|mostr|list|apresent)(?:ar|e)|di(?:zer|ga)|exib(?:ir|a))\b(?! ou\b| nem\b|,)"
PROIBIDO = re.compile(  # o que vem antes do trecho o proíbe
    # a negação rege um verbo de dizer ou mostrar, e nenhuma outra instrução começa no caminho
    r"(?:\b(?:proibid\w*|nada de|evit\w+)|" + NEGA + r"(?:(?:se|te|lhe|deve\w*|pode\w*)\s+){0,2}" + DIZER + r")\b:?"
    r"(?:(?!(?<!ex\.)(?<!como):|\b(?:apenas|somente|s[óo]|mas|e sim)\b|(?:[,;(—–-]| e) ?" + ORDEM + r").)*$"
    # ou está colada ao trecho: nunca um "vou transferir você"
    r"|" + NEGA + r"(?:\w+\s+){0,2}[\"'*`“‘(]*$", re.I)
TAG = re.compile(r"</?[^\W\d][\w-]*>")
FINAL = re.compile(r"transfer|transbord|encaminh(?!amento)|encerr|finaliz\w*_atend|contexto", re.I)  # "encaminhamento" é pedido médico
SEM_CAMPO = re.compile(r"Exemplo|Tool Specification", re.I)  # seção de manual que não se cola em campo nenhum
FRASE_EXECUCAO = "Executar a função é uma ação"
FRASE_RECUSA = "Posso ajudar apenas com o atendimento"
TETO_SECAO1 = 950
LIGACAO = re.compile(  # `função`, `função` → `parâmetro`; entre os dois, uma nota ou o que a função devolve
    r"((?:`[\w*]+`(?:, | e )?)+)(\s*\((?!par[âa]metro)[^)]*\)|\s*(?:→|->)\s*(?:retorno|leitura|sele[çc]|compara|`\w+\[))?"
    r"\s*(?:(?:(?:→|->)\s*(?:parâmetro |chave )?|\(par[âa]metro )`([\w.]+)`)?")

VALOR = "Valor (Regex | Enum)"
CAMPOS_TELA = ("Nome", "Tipo", VALOR, "Obrigatório", "Descrição")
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
            if "Nome" in c and "Tipo" in c:
                cab = c
                continue
            if "Variável" in l and "Regra de Validação" in l:
                antiga = True
                continue
            m = re.match(r"^`?_{0,2}([A-Z][A-Z0-9_]+?)_{0,2}`?$", c[0])
            if m and cab:  # linha partida por pipe sem escape: declarada, mas sem os campos
                linhas[m.group(1)] = dict(zip(cab, c)) if len(c) == len(cab) else linhas.get(m.group(1), {})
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
    blocos = {k: v for k, v in blocos.items() if v}
    # formato até 16/12/2026: a célula diz "ver Valores longos", e a lista fica num bloco com o nome da variável
    for nome, valor in re.findall(r"^\*\*`?_{0,2}([A-Z][A-Z0-9_]+?)_{0,2}`?\*\*\s*\n+```[^\n]*\n(.*?)\n```", texto, re.M | re.S):
        if "Valores longos" in (linhas or blocos).get(nome, {}).get(VALOR, ""):
            (linhas or blocos)[nome][VALOR] = valor
    return nomes, linhas or blocos, "tabela" if linhas else "blocos" if blocos else "antiga" if nomes else None


def ligacoes(texto):
    """(variável, coluna ou campo Funções), nos três formatos de dicionário; num cliente integrado a coluna é Parâmetro."""
    col = None
    for l in texto.split("\n"):
        c = celulas(l) if l.startswith("|") else []
        if not c:
            col = None
        elif col is None:
            col = next((i for i, h in enumerate(c) if h.startswith(("Fun", "Parâm"))), -1)
        elif 0 <= col < len(c):
            yield c[0].strip("`_ "), c[col]
    for nome, campos in variaveis_declaradas(texto)[1].items():
        if "Funções" in campos:
            yield nome, campos["Funções"]


def reg(nivel, texto):
    resultados.append((nivel, texto))


def ler(p):
    return io.open(p, encoding="utf-8-sig", errors="replace").read()  # o PowerShell 5.1 grava com BOM


def arquivos(pasta):
    return sorted(f for f in os.listdir(pasta) if os.path.isfile(os.path.join(pasta, f))) if os.path.isdir(pasta) else []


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


def colado(manual):
    """As duas seções do manual que se colam na plataforma. Exemplos e JSON Schema não têm campo."""
    return ([v for k, v in secoes(manual).items() if not SEM_CAMPO.search(k)] + ["", ""])[:2]


def tokens(texto):
    try:
        import tiktoken
    except ImportError:
        return None
    return len(tiktoken.get_encoding("o200k_base").encode(" ".join(texto.split())))


def pre_atendimento(cli):
    """Pré-atendimento tem base em ferramentas/dados; sem nenhuma, só a função de transbordo. O resto é integrado."""
    pasta = lambda *p: os.path.join(cli, "ferramentas", *p)
    if any(f.endswith(".json") for f in arquivos(pasta("dados"))):
        return True
    return not os.path.isdir(pasta("endpoints")) and (
        os.path.isdir(pasta("dados")) or all(FINAL.search(f) for f in arquivos(pasta("manuais")) if f.endswith(".md")))


def afirma(padrao, texto):
    """O primeiro trecho (o grupo, se houver) fora de uma proibição: a regra que proíbe cita o que proíbe."""
    for m in re.finditer(padrao, texto, re.I):
        if not PROIBIDO.search(re.split(r"[.!?;]\s|\n", texto[:m.start(m.lastindex or 0)])[-1]):
            return m


def vazio(v):
    """Lista vazia, null ou texto vazio em qualquer nível."""
    return v in ([], None, "") or any(map(vazio, v.values() if isinstance(v, dict) else v if isinstance(v, list) else ()))


def parametros(cli, texto):
    """{função: JSON Schema dos parâmetros}, pelas ligações do dicionário e pelos campos da tela."""
    nomes, cadastro, _ = variaveis_declaradas(texto)
    pasta, integrado = os.path.join(cli, "ferramentas"), not pre_atendimento(cli)
    recebe = {f[:-3]: {} for f in arquivos(os.path.join(pasta, "manuais")) if f.endswith(".md")}
    leem = {f for f in recebe if os.path.isfile(os.path.join(pasta, "dados", f + ".json"))}  # leem a base: não recebem nada
    for nome, uso in ligacoes(texto):
        for fs, nota, p in LIGACAO.findall("" if re.search("n[ãa]o é par[âa]metro", uso) else uso):
            p = p.strip("_")
            for f in (f for c in re.findall(r"`([\w*]+)`", fs) for f in recebe if re.fullmatch(c.replace("*", r"\w*"), f)):
                # no integrado, o campo da função é a própria variável (ela vai na URL) e o que segue a seta é o nome na URL
                if p or not (integrado or nota or f in leem):
                    recebe[f][nome if integrado or not p else p] = nome
    outras = [f for f in recebe if f not in leem]
    if not any(recebe.values()) and len(outras) == 1:  # dicionário que diz isso em prosa, ou só com o nome do parâmetro
        proprio = {n: uso.strip("`") for n, uso in ligacoes(texto) if re.fullmatch(r"`\w+`", uso)}
        if len(set(proprio.values())) < len(proprio):  # repetido em várias linhas, é nome de função
            proprio = {}
        recebe[outras[0]] = {proprio.get(n, n): n for n in sorted(nomes - {"CONTATO"})}
    saida = {}
    for f, ps in recebe.items():
        saida[f] = {"type": "object", "properties": {}, "required": []}
        for p, nome in ps.items():
            campos = {k: v.strip("` ") for k, v in cadastro.get(nome, {}).items()}
            d = saida[f]["properties"][p] = {"type": "number" if campos.get("Tipo") == "number" else "string", "description": campos.get("Descrição", "")}
            if campos.get("Tipo") == "enum" and "Valores longos" not in campos.get(VALOR, ""):
                d["enum"] = [v.strip("` ") for v in campos.get(VALOR, "").split(",")]
            # em função que lê a base, o dicionário mistura obrigatoriedade de trilha
            if campos.get("Obrigatório") == "Sim" and f not in leem:
                saida[f]["required"].append(p)
    return saida


def main(cli):
    agente_p = os.path.join(cli, "config", "agente.md")
    if not os.path.isfile(agente_p):
        print("FALHA  não achei config/agente.md em %s" % cli)
        return 1
    agente = ler(agente_p)
    corpo = agente[agente.find("## 1."):] if "## 1." in agente else agente
    dados = [f for f in arquivos(os.path.join(cli, "ferramentas", "dados")) if f.endswith(".json")]
    man_dir = os.path.join(cli, "ferramentas", "manuais")
    manuais = [f for f in arquivos(man_dir) if f.endswith(".md")]
    base = pre_atendimento(cli)
    print("Categoria: %s" % ("Base de conhecimento" if base else "Integrado"))

    # --- prompt
    sec = secoes(agente)
    titulos = list(secoes(corpo))
    certas = len(titulos) == 4 and all(re.match(r"\d\.", s) for s in titulos)
    reg("OK" if certas else "FALHA", "agente.md tem %d seções `##` (esperado 4, numeradas)%s" % (len(titulos), "" if certas else ": %s" % titulos))
    inicio = agente[:agente.find(corpo)].count("\n")
    linhas = [(inicio + i + 1, l) for i, l in enumerate(corpo.split("\n"))]
    enfase = [n for n, l in linhas if re.search(r"(?<!\*)\*\*(?!\*)", re.sub(r"`[^`]*`", "", l))]  # `***` é máscara de CPF
    # instrução que ENSINA o `**` (ex.: "destaque com **negrito**"), não o `**` usado na própria redação
    instrui = [n for n, l in linhas if re.search(r"`\*\*[^`]*\*\*`|\*\*(negrito|texto|destaque)\*\*", l, re.I) and not re.search(r"\b(nunca|jamais|n[ãa]o|proibid\w*)\b", l, re.I)]
    if instrui:
        reg("FALHA", "instrução de destaque com `**` (WhatsApp mostra literal), linhas %s" % instrui[:10])
    elif enfase:
        reg("INFO", "%d linha(s) do prompt usam `**` como ênfase do próprio texto" % len(enfase))
    despedida = DESPEDIDA + (r"|despe(?:dir|[çc]a)-se" if base else "")  # no integrado sem encerramento, quem se despede é o agente
    m = afirma(despedida, corpo)
    reg(("FALHA" if base else "INFO") if m else "OK", "despedida ou aviso de transferência no prompt" + (": \"%s\"" % m.group(0) if m else ""))
    m = re.search(r"config/|ferramentas/|§\s?\d", corpo)
    reg("FALHA" if m else "OK", "caminho de arquivo ou número de seção no prompt" + (": \"%s\"" % m.group(0) if m else ""))
    m = TAG.search(corpo)
    reg("FALHA" if m else "OK", "tag XML estruturando o prompt" + (": %s" % m.group(0) if m else ""))

    # no Integrado, bloco ausente é INFO: há agente no formato anterior a eles, e a ausência se julga lendo
    ausente = "FALHA" if base else "INFO"
    diretrizes = next((v for k, v in sec.items() if k.startswith("2.")), "")
    primeiro = re.search(r"^###\s*(.+)$", diretrizes, re.M)
    if primeiro and "Regras Críticas" in primeiro.group(1):
        bloco = re.split(r"^###", diretrizes[primeiro.end():], flags=re.M)[0]
        recuos = re.findall(r"^( *)(?:[-*•]|\d+[.)])\s", bloco, re.M)
        itens = recuos.count(min(recuos, default=""))  # subitem não é outra regra
        reg("OK" if 3 <= itens <= 5 else "FALHA", "Regras Críticas abre as Diretrizes com %d itens (esperado 3 a 5)" % itens)
    else:
        reg(ausente, "Regras Críticas não é o primeiro bloco das Diretrizes de Atendimento")
    corrido = " ".join(corpo.split())  # a frase pode estar quebrada em duas linhas
    reg("OK" if FRASE_EXECUCAO in corrido else ausente, "formulação literal de execução " + ("do transbordo" if base else "da função"))
    reg("OK" if re.search(r"^###.*Bordas", corpo, re.M | re.I) else ausente, "bloco Bordas")
    reg("OK" if re.search(r"^###.*Formato da Resposta", corpo, re.M | re.I) else ausente, "bloco Formato da Resposta")
    reg("OK" if FRASE_RECUSA in corrido else "FALHA", "Proteção contra Manipulação com a frase literal de recusa")
    if base:
        obs = corpo.count("__IA_OBSERVACOES__")
        reg("OK" if obs == 1 else "FALHA", "__IA_OBSERVACOES__ citada %d vez(es) no prompt (esperado 1)" % obs)
        define = next((p for p in re.split(r"\n\s*\n|\n(?=#)", corpo) if "__IA_OBSERVACOES__" in p), "") if obs == 1 else ""
        if define and not ("caracteres" in define and re.search(r"disse|enviou|retorn", define)):
            reg("INFO", "__IA_OBSERVACOES__ sem teto em caracteres, ou sem a restrição ao que o usuário disse ou enviou e a função retornou")
    else:
        m = afirma(CORTE, corpo)
        reg("FALHA" if m else "OK", "lista de retorno cortada (o padrão é mostrar todos os itens)" + (": \"%s\"" % m.group(0) if m else ""))
        m = afirma(SEPARADA, corpo)
        reg("FALHA" if m else "OK", "preparo em mensagem separada (a plataforma envia uma por turno)" + (": \"%s\"" % m.group(0) if m else ""))

    # --- variáveis e card
    var_p, card_p = os.path.join(cli, "config", "variaveis.md"), os.path.join(cli, "config", "clienteinfo.json")
    declaradas, cadastro, funcoes = set(), {}, {}
    if os.path.isfile(var_p):
        variaveis = ler(var_p)
        declaradas, cadastro, formato = variaveis_declaradas(variaveis)
        partidas = [n for n, campos in cadastro.items() if not campos]
        if partidas:
            reg("FALHA", "linha do dicionário sem as colunas do cabeçalho (pipe na célula ou no cabeçalho vai escapado, `\\|`): %s" % partidas)
        na_descricao = []
        for nome, campos in ((n, c) for n, c in cadastro.items() if c):
            falta = [c for c in CAMPOS_TELA if c not in campos]
            if falta:
                reg("FALHA", "variável %s sem os campos da tela %s" % (nome, falta))
                continue
            tipo, valor = campos["Tipo"].strip("` "), campos[VALOR].strip("` ")
            if "Valores longos" in valor:
                reg("FALHA", "variável %s aponta para Valores longos sem bloco **%s**" % (nome, nome))
            elif valor.count(",") > 4 if tipo == "enum" else valor not in ("", "—", "-"):
                na_descricao.append(nome)
            if tipo not in TIPOS:
                reg("FALHA", "variável %s com Tipo \"%s\" (a tela aceita string, number e enum)" % (nome, tipo))
            elif tipo == "enum" and valor in ("", "—", "-"):
                reg("FALHA", "variável %s é enum sem valores" % nome)
            if campos["Obrigatório"].strip("` ") not in ("Sim", "Não"):
                reg("FALHA", "variável %s com Obrigatório \"%s\" (Sim ou Não)" % (nome, campos["Obrigatório"]))
        funcoes = {f: p for f, p in parametros(cli, variaveis).items() if p["properties"]} if cadastro else {}
        if "\n## Valores longos" in variaveis:
            reg("INFO", "dicionário com `## Valores longos` (formato até 16/12/2026); o atual põe os valores na Descrição")
        elif na_descricao:
            reg("INFO", "campo Valor com regex, ou enum com mais de 5 valores: %s — o padrão é Tipo string, `—` no Valor e os valores na Descrição" % na_descricao)
        if formato == "tabela":
            reg("OK", "dicionário em tabela com os campos da tela: %d variáveis" % len(cadastro))
        elif formato == "blocos":
            reg("INFO", "dicionário em blocos (formato de 27/11 a 08/12/2026); o atual é tabela com os campos da tela")
        elif formato == "antiga":
            reg("INFO", "dicionário em tabela de quatro colunas (formato até 27/11/2026); o atual é tabela com os campos da tela")
        tel = [l.strip()[:90] for l in (corpo + "\n" + variaveis).split("\n") if re.search(r"telefone|celular", l, re.I) and not re.search(r"(?i:\bnunca\b|\bjamais\b|\bnão use\b|\bdo contato\b)|CONTATO", l)]
        if tel:
            reg("INFO", "menção a telefone — o do contato vem em __CONTATO__; confira se é outro: %s" % tel[:3])
    else:
        reg("FALHA", "config/variaveis.md não existe")
    if not os.path.isfile(card_p):
        reg("FALHA", "config/clienteinfo.json não existe")
    else:
        try:
            bruto = io.open(card_p, encoding="utf-8-sig").read()  # sem o `replace` de `ler`: letra trocada é defeito
            card = json.loads(bruto)
            reg("OK", "clienteinfo.json é JSON válido")
            no_card = {re.sub(r"^_+|_+$", "", t) for t in re.findall(r"__([A-Z][A-Z0-9_]+)__", bruto)}
            for bloco in (b for item in card for b in item.get("informacoes", [])):
                pares = [len(p) for p in bloco.get("informacoes", [])]
                if len(pares) != 2 or pares[0] != pares[1]:
                    reg("FALHA", "card desalinhado em \"%s\": listas de tamanho %s (esperado duas iguais, rótulos e tokens)" % (bloco.get("titulo"), pares))
            sem_decl = sorted(no_card - declaradas - {"CONTATO"})
            reg("FALHA" if sem_decl else "OK", "token do card sem variável declarada" + (": %s" % sem_decl if sem_decl else ""))
            # controle quem lê é a plataforma; o que só vai para outra função, fora o transbordo e as que leem a base, tem quem o use
            todas = {f[:-3] for f in manuais}
            coleta = {f for f in todas if f + ".json" in dados or FINAL.search(f) and "contexto" not in f}
            recebem = ((n, todas & set(re.findall(r"`(\w+)`", uso))) for n, uso in (ligacoes(variaveis) if declaradas else ()))
            usadas = {n for n, fs in recebem if fs and not fs & coleta}
            fora = sorted(n for n in declaradas - no_card - usadas - {"CONTATO"} if not re.search("FILA|RESOLVIDO", n))
            if fora and base:
                reg("FALHA", "variável declarada e ausente do card, a atendente não a vê: %s" % fora)
        except (ValueError, AttributeError, TypeError) as e:
            reg("FALHA", "clienteinfo.json inválido ou fora do formato: %s" % e)

    # --- manuais
    sempre_ativo = [corpo]
    for f in manuais:
        t = ler(os.path.join(man_dir, f))
        s = secoes(t)
        titulos = list(s)
        normal = [re.sub(r"^\d\.\s*", "", x).lower() for x in titulos]
        if normal != [re.sub(r"^\d\.\s*", "", x).lower() for x in SECOES_MANUAL]:
            antigo = any(r in " ".join(titulos) for r in ROTULOS_ANTIGOS)
            reg("FALHA", "%s: seções %s (esperado as 2 com o nome do campo)%s" % (f, titulos, " — rótulo antigo, migrar" if antigo else ""))
        s1, s2 = colado(t)
        campos = s1 + "\n" + s2
        if re.search(r"FUNÇÃO:", campos):
            reg("FALHA", "%s: cabeçalho `FUNÇÃO:` na §2, pago em todo turno" % f)
        if "Tool Specification" in t:
            reg("FALHA", "%s: seção de JSON Schema não deveria existir" % f)
        s1 = re.sub(r"^-{3,}\s*$", "", s1, flags=re.M).strip()
        if len(s1) > TETO_SECAO1:
            reg("FALHA", "%s: Objetivo da Função com %d caracteres (teto %d)" % (f, len(s1), TETO_SECAO1))
        if TAG.search(campos):
            reg("FALHA", "%s: tag XML" % f)
        if re.search(r"config/|ferramentas/|§\s?\d", campos):
            reg("FALHA", "%s: caminho de arquivo ou número de seção" % f)
        m = afirma(despedida, campos)
        if m:
            reg("FALHA" if base else "INFO", "%s: despedida ou aviso de transferência: \"%s\"" % (f, m.group(0)))
        if not base and re.search(r"__[A-Z][A-Z0-9_]+__", s2) and "Pré-requisitos:" not in s2:
            reg("INFO", "%s: §2 sem a linha `Pré-requisitos:` (obrigatória em função com endpoint)" % f)
        sempre_ativo.append(campos)
    nomes = {re.sub(r"^\d+_", "", f[:-3]) for f in manuais}
    citadas = {c for c in re.findall(r"`(?:\d+_)?([a-z]+_\w+)`", corpo) if c.split("_")[0] in {n.split("_")[0] for n in nomes}}
    if citadas - nomes:
        reg("INFO", "função citada no prompt sem manual com esse nome: %s" % sorted(citadas - nomes))

    # --- sobra de modelo: marca que só existe enquanto o agente está sendo escrito
    sobra = r"«|»|\[PERGUNTAR\]" + ("" if base else r"|\{(?!\")")
    for f, t in [("agente.md", corpo)] + [(f, ler(os.path.join(man_dir, f))) for f in manuais]:
        m = re.search(r"[^\n]{0,30}(%s)[^\n]{0,30}" % sobra, t)
        if m:
            reg("FALHA", "%s: marca do modelo que ficou no texto: \"%s\"" % (f, m.group(0).strip()))

    # --- sequência pós-gravação: no Animati, anexo e preparo são etapas obrigatórias do agente
    end_dir = os.path.join(cli, "ferramentas", "endpoints")
    endpoints = " ".join(ler(os.path.join(end_dir, f)) for f in arquivos(end_dir))
    if "netpacs" in endpoints:
        print("Integração: Animati (netpacs)")
        for nome in ("IA_ANEXO_STATUS", "IA_PREPARO_STATUS"):
            reg("OK" if nome in declaradas else "FALHA", "%s declarada (status obrigatório no transbordo de concluído)" % nome)
        for etapa, raiz in (("anexar", "anex"), ("preparo", "preparo")):
            achou = any(raiz in f.lower() for f in manuais)
            reg("OK" if achou else "FALHA", "manual da função de %s existe" % etapa)
    elif "clinux" in endpoints.lower():
        print("Integração: Clinux")
    preparo = [re.escape(f[:-3]) for f in manuais if "preparo" in f.lower()]
    if endpoints and preparo and any("anex" in f.lower() for f in manuais):
        sequencia = re.search(r"anex\w*[^\n]{0,250}(%s|função de (buscar o )?preparo|buscar o preparo|→ (buscar )?(o )?preparo)" % "|".join(preparo), corpo, re.I)
        reg("OK" if sequencia else "FALHA", "prompt manda anexar e depois buscar o preparo, após a gravação")

    # --- dados
    for f in dados:
        p = os.path.join(cli, "ferramentas", "dados", f)
        try:
            tem_vazio = vazio(json.load(io.open(p, encoding="utf-8-sig")))
        except ValueError as e:
            reg("FALHA", "%s inválido: %s" % (f, e))
            continue
        if tem_vazio:
            reg("FALHA", "%s: `[]`, `null` ou `\"\"` — lido como \"nenhum\", use sentinela explícita ou tire a chave" % f)

    # --- grafia da fila entre os arquivos do cliente (caixa e acento)
    for nome in sorted(n for n in declaradas if "FILA" in n):
        campos = cadastro.get(nome, {})
        partes = campos.get(VALOR, "").split(",")
        if campos.get("Tipo", "").strip("` ") != "enum":
            partes = re.split(r"[,;]| ou |\.\s", campos.get("Descrição", "").partition(":")[2])
            partes += [x for p in partes if " e " in p for x in p.split(" e ")]  # o " e " pode ser do nome ou da lista
        filas = [f for f in (p.strip("`. ") for p in partes) if f and f != "—"]
        if not filas:
            reg("INFO", "grafia da fila não conferida: %s não traz os valores no formato da tela; compare à mão" % nome)
        textos = [(a, ler(os.path.join(r, a))) for sub in ("config", "ferramentas")
                  for r, _, fs in os.walk(os.path.join(cli, sub)) for a in fs if a.endswith((".md", ".json"))]
        for fila in filas:
            # só em crase, aspas, asterisco ou célula, ou depois de "fila" ou "=": solta na frase, é palavra comum
            grafia = r"[ _-]".join(map(re.escape, re.split(r"[ _-]", sem_acento(fila))))
            padrao = re.compile(r"(?:[`\"'*|]\s*(?=%s\s*[`\"'*|])|(?:=|\bfila\b(?: como)?)[^\w.\n]*)(%s)(?!\w)" % (grafia, grafia), re.I)
            variantes = sorted({"%s em %s" % (x[m.start(1):m.end(1)], a) for a, x in textos
                                for m in padrao.finditer(sem_acento(x)) if x[m.start(1):m.end(1)] != fila})
            if variantes:
                reg("INFO", "fila \"%s\" aparece com outra grafia (pode ser outra coisa com o mesmo nome): %s" % (fila, variantes[:5]))

    neg = [n for n, l in linhas if re.search(r"n[ãa]o (realiza|atende|oferece)(mos|m)?\b", l, re.I) and not re.search(r"\b(nunca|jamais)\b", l, re.I)]
    if neg:
        reg("INFO", "%d negativa(s) no prompt, linhas %s — cada uma precisa de lista de exclusão do cliente" % (len(neg), neg[:10]))

    for nivel, texto in resultados:
        print("%-5s  %s" % (nivel, texto))
    n = tokens("\n".join(sempre_ativo))
    print("Sempre-ativo (4 campos + 2 seções de %d manual(is), sem o schema): %s"
          % (len(manuais), "%d tokens o200k_base" % n if n is not None else "não medido (tiktoken ausente)"))
    if n is not None and funcoes:
        print("Total por turno, com os parâmetros de %d função(ões) pelo dicionário: %d tokens" % (len(funcoes), n + sum(
            tokens(json.dumps({"type": "function", "name": f, "parameters": p}, ensure_ascii=False, separators=(",", ":"))) for f, p in funcoes.items())))
    elif n is not None:
        print("Total por turno: não medido, porque o dicionário não liga os campos da tela às funções")
    return 1 if any(n == "FALHA" for n, _ in resultados) else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")  # console cp1252 não tem "→" nem "—"
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
