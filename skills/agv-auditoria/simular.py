# -*- coding: utf-8 -*-
"""Simula conversas com um agente virtual: um modelo Claude pequeno faz o agente e outro faz o paciente.

Uso:   python simular.py <pasta do cliente> <cenarios.json> [repetições] ["nome de um cenário" ...]
Saída: as conversas em <cenarios>.md, ao lado do arquivo, e o resumo no terminal. Não dá nota: quem julga é quem lê.
       Com nomes de cenário, roda só eles e troca só a parte deles no .md.

cenarios.json:
  {"cenarios": {
     "Exame por convênio, até a transferência": {
       "esperado": "o que o agente tem de fazer, escrito antes de rodar",
       "falas": ["Oi, quero marcar uma mamografia"],
       "paciente": "Maria Souza Lima, CPF 123.456.789-09, nascida em 10/05/1980. Vai pela Unimed. Não tem o pedido.",
       "respostas": {"get_convenios": "ERRO"}}},
   "respostas": {"gravar_exame": {"valor": 1}, "gravar_exame#2": "ERRO"},
   "globais": {"__CONTATO__": "31999990000"}}

  falas      ditas ao pé da letra, uma por mensagem; a primeira abre a conversa
  paciente   começa pelo nome completo, e diz o que quer, que dados tem e o que recusa: responde depois das falas. Sem ele, a conversa
             acaba nelas
  respostas  o que a função devolve; "#2" vale só na 2ª chamada e "ERRO" é falha técnica. No cenário, vence a do arquivo.
             Transferência e encerramento ficam de fora: com retorno escrito, a conversa não termina neles
  globais    variáveis que a plataforma preenche, no prompt e nos manuais

O agente recebe o que a plataforma envia: os 4 campos, as 2 seções de cada manual e os parâmetros do dicionário. Função com
JSON em ferramentas/dados devolve o JSON; transferência e encerramento terminam a conversa; qualquer outra precisa estar
em "respostas" (no agente integrado, todas).

Limites: o modelo não é o da plataforma: falha aqui é sinal de texto ambíguo, e acerto não prova nada. Foto é texto,
"[FOTO: o que aparece nela]". A CLI informa a data de hoje ao modelo, e a plataforma não. Usa a CLI `claude` e a cota dela.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from verificar import celulas, ler, secoes, variaveis_declaradas

MODELO = "claude-haiku-5-5"
PARALELO = 6  # conversas ao mesmo tempo; cada uma abre dois processos da CLI
LIMITE = 25  # mensagens do paciente por conversa
TEMPO = 480  # segundos por conversa
FINAL = re.compile(r"transfer|transbord|encaminh(?!amento)|encerr|finaliz\w*_atend|contexto", re.I)  # "encaminhamento" é pedido médico
# paciente fora do papel. A CLI mostra ao modelo o e-mail e a pasta do dono do computador, e ele já se apresentou com os dois
DONO = os.path.basename(os.path.expanduser("~"))
FORA = re.compile(r"\bsou (?:uma? )?(?:agente |assistente |modelo )?(?:de )?IA\b|\bnão sou atendente\b|papel de (?:paciente|atend)|simula\w+ (?:uma? |de )?paciente"
                  r"|responder como (?:uma? )?paciente|mensagem (?:como (?-i:[A-Z])|d[aeo] paciente|que você colou)|\bbriefing\b|[\w.+-]+@[\w-]+\.\w+"
                  + ("|" + re.escape(DONO) if " " in DONO else ""), re.I)
FOTO = "\n\n---\nNesta conversa, foto ou arquivo enviado pelo usuário chega como [FOTO: o que aparece nela]."
PACIENTE = """Você faz o papel de um paciente que conversa pelo WhatsApp com o atendimento de uma clínica. Tudo o que você recebe foi escrito pelo atendimento, para você. Responda só com a próxima mensagem do paciente.

Quem você é e o que quer:
%s

O que você já escreveu: %s

Como responder:
- Uma mensagem curta, como se escreve no WhatsApp, só com o que foi pedido agora. Pediram mais de um dado: dê todos os pedidos.
- O que está acima vale mais que o que o atendimento oferece: o que você não quer, não tem ou recusa, recuse toda vez, mesmo que ele insista.
- Não adiante dado que ninguém pediu. Dado que não está acima: diga que não tem agora, sem inventar.
- Lista numerada: responda com o número da opção que serve para você.
- Não pergunte de novo o que já foi respondido.
- Foto ou arquivo: só se estiver descrito acima. Escreva [FOTO: o que aparece nela].
- Não aja como atendente, não corrija o atendimento e não diga que é um teste.
- Quando o assunto acabou e não há pergunta para responder, escreva só FIM."""


def base(cli, funcao):
    p = os.path.join(cli, "ferramentas", "dados", funcao + ".json")
    return p if os.path.isfile(p) else None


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


def funcoes(cli):
    """Funções do cliente no formato MCP: descrição = as 2 seções do manual; parâmetros = dicionário."""
    texto = ler(os.path.join(cli, "config", "variaveis.md"))
    nomes, cadastro, _ = variaveis_declaradas(texto)
    pasta = os.path.join(cli, "ferramentas", "manuais")
    manuais = [a[:-3] for a in sorted(os.listdir(pasta)) if a.endswith(".md")]
    integrado = not os.path.isdir(os.path.join(cli, "ferramentas", "dados"))
    params = {m: {} for m in manuais}
    for nome, cel in ligacoes(texto):
        for fs, p in re.findall(r"((?:`\w+`(?: \([^)]*\))?(?:, | e )?)+)\s*(?:(?:→|->)\s*(?:parâmetro |chave )?`([\w.]+)`)?", cel):
            for f in re.findall(r"`(\w+)`", fs):
                # no integrado, o campo da função é a própria variável (ela vai na URL) e o que segue a seta é o nome na URL
                if f in params and (p or not integrado and not base(cli, f)):
                    params[f][nome if integrado or not p else p] = nome
    sem_base = [m for m in manuais if not base(cli, m)]
    if not any(params.values()) and len(sem_base) == 1:  # dicionário que diz isso em prosa
        params[sem_base[0]] = {n: n for n in sorted(nomes)}
    out = []
    for m in manuais:
        props, obrig = {}, []
        for p, nome in params[m].items():
            campos = {k: v.strip("` ") for k, v in cadastro.get(nome, {}).items()}
            props[p] = {"type": "number" if campos.get("Tipo") == "number" else "string", "description": campos.get("Descrição", "")}
            valor = campos.get("Valor (Regex | Enum)", "")
            if campos.get("Tipo") == "enum" and "Valores longos" not in valor:  # formato antigo: a lista fica noutra seção
                props[p]["enum"] = [v.strip("` ") for v in valor.split(",")]
            # em função de consulta, o dicionário mistura obrigatoriedade de trilha
            if campos.get("Obrigatório") == "Sim" and not base(cli, m):
                obrig.append(p)
        desc = re.sub(r"^(```\w*|-{3,})\s*$", "", "\n".join(secoes(ler(os.path.join(pasta, m + ".md"))).values()), flags=re.M)
        out.append({"name": m, "description": desc.strip(), "inputSchema": {"type": "object", "properties": props, "required": obrig}})
    return out


def defeitos(esquema, args):
    """O que faria a plataforma descartar a chamada, sem erro visível."""
    props = esquema["properties"]
    return (["falta %s" % k for k in esquema["required"] if not str(args.get(k, "")).strip()]
            + ["%s=%s fora da lista" % (k, v) for k, v in args.items() if v and v not in props.get(k, {}).get("enum", [v])])


def carrega(arq):
    d = json.loads(ler(arq))
    cenarios = {n: {"falas": c} if isinstance(c, list) else c for n, c in d.get("cenarios", d).items()}
    return cenarios, d.get("respostas", {}), {"__CONTATO__": "31999990000", **d.get("globais", {})}


def preenche(texto, globais):
    for k, v in globais.items():
        texto = texto.replace(k, v)
    return texto


def servidor(cli, arq, nome):
    """Servidor MCP mínimo por stdio, um por conversa: faz a base de conhecimento ou o sistema da clínica."""
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    cenarios, respostas, globais = carrega(arq)
    do_cenario = cenarios[nome].get("respostas", {})
    respostas = {**{k: v for k, v in respostas.items() if k.split("#")[0] not in do_cenario}, **do_cenario}
    ferramentas = funcoes(cli)
    for f in ferramentas:
        for x in (f, *f["inputSchema"]["properties"].values()):
            x["description"] = preenche(x["description"], globais)
    vezes = Counter()
    for linha in sys.stdin:
        m = json.loads(linha)
        if "id" not in m:
            continue
        r = {}
        if m["method"] == "initialize":
            r = {"protocolVersion": m["params"]["protocolVersion"], "capabilities": {"tools": {}},
                 "serverInfo": {"name": "agente", "version": "1"}}
        elif m["method"] == "tools/list":
            r = {"tools": ferramentas}
        elif m["method"] == "tools/call":
            f = m["params"]["name"]
            vezes[f] += 1
            x = respostas.get("%s#%d" % (f, vezes[f]), respostas.get(f))
            if x is None:
                x = json.loads(ler(base(cli, f))) if base(cli, f) else "ok"
            texto = "Error: Request timed out" if x == "ERRO" else x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)
            r = {"content": [{"type": "text", "text": texto}], "isError": x == "ERRO"}
        print(json.dumps({"jsonrpc": "2.0", "id": m["id"], "result": r}, ensure_ascii=False), flush=True)


def grava(tmp, texto):
    with tempfile.NamedTemporaryFile("w", dir=tmp, delete=False, encoding="utf-8") as f:
        f.write(texto)
    return f.name


def abre(tmp, prompt, *extra):
    """Um processo da CLI por papel, aberto a conversa inteira."""
    env = {**os.environ, "MAX_THINKING_TOKENS": "0"}
    env.pop("CLAUDECODE", None)
    return subprocess.Popen(
        [shutil.which("claude"), "-p", "--model", MODELO, "--system-prompt-file", grava(tmp, prompt), "--tools", "", "--strict-mcp-config",
         "--setting-sources", "", "--disable-slash-commands", "--no-session-persistence", "--input-format", "stream-json",
         "--output-format", "stream-json", "--verbose", *extra],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8", cwd=tmp, env=env)


def turno(proc, msg):
    """Envia uma mensagem e devolve, em ordem, os textos e as chamadas de função da resposta."""
    proc.stdin.write(json.dumps({"type": "user", "message": {"role": "user", "content": msg}}, ensure_ascii=False) + "\n")
    proc.stdin.flush()
    eventos = []
    for linha in proc.stdout:
        try:
            e = json.loads(linha)
        except ValueError:
            continue
        if e.get("type") == "assistant":
            for b in e["message"]["content"]:
                if b["type"] == "text" and b["text"].strip():
                    eventos.append(("texto", b["text"].strip()))
                elif b["type"] == "tool_use":
                    eventos.append(("função", b["name"].split("__")[-1], b["input"]))
        elif e.get("type") == "result":
            if e.get("is_error"):
                raise RuntimeError(str(e.get("result") or e.get("subtype"))[:300])
            return eventos
    raise RuntimeError("a CLI encerrou sem responder, ou a conversa passou de %d minutos" % (TEMPO // 60))


def conversa(tmp, cli, arq, nome, c, prompt, esquemas, finais):
    mcp = grava(tmp, json.dumps({"mcpServers": {"agente": {"command": sys.executable,
                "args": [os.path.abspath(__file__), "--servidor", cli, arq, nome]}}}))
    falas = list(c["falas"])
    procs = [abre(tmp, prompt + FOTO, "--mcp-config", mcp, "--allowedTools", "mcp__agente")]
    if c.get("paciente"):
        procs.append(abre(tmp, PACIENTE % (c["paciente"], " / ".join(falas))))
    vigia = threading.Timer(TEMPO, lambda: [p.kill() for p in procs])
    vigia.start()
    out, saiu = [], ""
    limpa = lambda t: t.replace("```", "'''").replace("\n", "\n  ")  # nada na fala pode parecer título ou bloco do .md
    try:
        msg = falas.pop(0)
        for _ in range(LIMITE):
            out.append("PACIENTE: " + limpa(msg))
            ditas = []
            for tipo, x, *args in turno(procs[0], msg):
                if tipo == "texto":
                    out.append("AGENTE: " + limpa(x))
                    ditas.append(x)
                    continue
                ruim = defeitos(esquemas[x], args[0]) if x in esquemas else ["não existe"]
                out.append("FUNÇÃO: %s %s%s" % (x, json.dumps(args[0], ensure_ascii=False), " ⚠ DESCARTADA: " + "; ".join(ruim) if ruim else ""))
                if x in finais:  # texto depois dela é a CLI que obriga
                    return "\n".join(out + ["FIM: " + x])
            if falas:
                msg = falas.pop(0)
            elif len(procs) == 2:
                resposta = turno(procs[1], "\n".join(ditas) or "(o atendimento não escreveu nada)")
                msg = re.sub(r"[\s*]*\bFIM\W*$", "", "\n".join(t for _, t in resposta))
                if set(FORA.findall(msg)) - set(FORA.findall(json.dumps(c, ensure_ascii=False))):
                    raise RuntimeError("o paciente saiu do papel")
                if not msg and "?" in "".join(ditas) and not saiu:  # é na resposta a "algo mais?" que o agente encerra
                    msg = saiu = "Não, só isso. Obrigado."
                if not msg:
                    return "\n".join(out + ["FIM: o paciente encerrou"])
            else:
                return "\n".join(out + ["FIM: acabaram as falas"])
        return "\n".join(out + ["FIM: %d mensagens sem chegar ao fim" % LIMITE])
    finally:
        vigia.cancel()
        for p in procs:
            p.kill()


def main(cli, arq, vezes=1, *so):
    cli, arq = os.path.abspath(cli), os.path.abspath(arq)
    cenarios, respostas, globais = carrega(arq)
    fs = funcoes(cli)
    esquemas = {f["name"]: f["inputSchema"] for f in fs}
    dadas = lambda c: {k.split("#")[0] for k in {**respostas, **c.get("respostas", {})}}
    erros = ["cenário que não existe: " + n for n in so if n not in cenarios]
    for n, c in cenarios.items():
        erros += ["\"%s\": falas é a lista do que o paciente diz ao pé da letra, com a primeira mensagem" % n] if not c.get("falas") or isinstance(c["falas"], str) else []
        # sem nome na ficha, o modelo usa o do dono do computador, que a CLI mostra a ele no caminho da pasta
        erros += ["\"%s\": paciente começa pelo nome completo, ex.: Maria Souza Lima, CPF…" % n] if c.get("paciente") and not re.match(
            r"[A-ZÀ-Ý][\w'-]+ (d[aeo]s? )?[A-ZÀ-Ý]", c["paciente"]) else []
        erros += ["\"%s\": não existe o campo %s" % (n, k) for k in sorted(set(c) - {"esperado", "falas", "paciente", "respostas"})]
        erros += ["\"%s\": não existe a função %s" % (n, f) for f in sorted(dadas(c) - set(esquemas))]
        erros += ["\"%s\": falta em respostas a chave \"%s\", com o que a função devolve" % (n, f) for f in esquemas
                  if not base(cli, f) and not FINAL.search(f) and f not in {**respostas, **c.get("respostas", {})}]
    if not shutil.which("claude"):
        erros.append("a CLI claude não está instalada: sem ela não há simulação")
    if erros:
        print("Nada foi rodado.\n" + "\n".join("- " + e for e in erros))
        return 1
    agente = ler(os.path.join(cli, "config", "agente.md"))
    prompt = agente[max(agente.find("## 1."), 0):]
    bases = "".join(ler(base(cli, f)) for f in esquemas if base(cli, f))
    versao = hashlib.sha1((prompt + json.dumps(fs) + bases).encode("utf-8")).hexdigest()[:7]
    prompt = preenche(prompt, globais)

    def uma(nome):
        c = cenarios[nome]
        finais = {f for f in esquemas if not base(cli, f) and f not in dadas(c)}
        for _ in range(2):  # falha técnica ou paciente fora do papel: tenta de novo uma vez
            try:
                return conversa(tmp, cli, arq, nome, c, prompt, esquemas, finais)
            except (RuntimeError, OSError) as e:
                erro = "ERRO: %s" % e
        return erro

    saida, inicio = os.path.splitext(arq)[0] + ".md", time.time()
    antes = secoes(ler(saida)) if so and os.path.isfile(saida) else {}
    nomes = [n for n in cenarios if not so or n in so]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp, ThreadPoolExecutor(PARALELO) as ex:
        feitas = list(ex.map(uma, [n for n in nomes for _ in range(vezes)]))
    novo = {n: "Esperado: %s\nRodado em %s · agente %s\n\n%s" % (
        cenarios[n].get("esperado", "—"), time.strftime("%d/%m/%Y %H:%M"), versao,
        "\n\n".join("### Conversa %d\n%s" % (j + 1, t) for j, t in enumerate(feitas[i * vezes:(i + 1) * vezes])))
        for i, n in enumerate(nomes)}
    todas = {n: novo.get(n) or antes[n].strip("\n") for n in cenarios if n in novo or n in antes}
    with open(saida, "w", encoding="utf-8") as f:
        f.write("".join("## %s\n%s\n\n" % x for x in todas.items()))
    print("%d conversas em %.0f s: %s" % (len(feitas), time.time() - inicio, saida))
    for n, t in todas.items():
        print("- %s: %s" % (n, ", ".join("%s ×%d" % x for x in Counter(re.findall(r"^(?:FIM: )?(ERRO|(?<=FIM: ).+)", t, re.M)).items())))
    for aviso, tem in (("não conta como teste, rode de novo", lambda t: "\nERRO: " in t),
                       ("a plataforma descartaria a chamada de função", lambda t: "⚠ DESCARTADA" in t),
                       ("rodado em outra versão do agente", lambda t: "· agente %s\n" % versao not in t)):
        quais = [n for n, t in todas.items() if tem(t)]
        if quais:
            print("ATENÇÃO, %s: %s" % (aviso, ", ".join(quais)))
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "--servidor":
        servidor(*sys.argv[2:])
        sys.exit(0)
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1, *sys.argv[4:]))
