# -*- coding: utf-8 -*-
"""Simula conversas com um agente de Base de conhecimento, usando um modelo Claude pequeno no papel dele.

Uso:   python simular.py <pasta do cliente> <cenarios.json> [repetições]
       cenarios.json: {"nome do cenário": ["1ª mensagem do usuário", "2ª mensagem", ...]}
Saída: as conversas, com cada chamada de função e seus parâmetros. Não dá nota: quem julga é quem lê.

O modelo recebe o que a plataforma envia: os 4 campos, as 2 seções de cada manual e os parâmetros do
dicionário. O JSON só aparece quando ele chama a função. Usa a CLI `claude` e consome a cota dela.

Limites: não é o modelo da plataforma — falha aqui é sinal de texto ambíguo, acerto não prova nada. A CLI
informa a data ao modelo e o obriga a escrever algo depois da última função: ignore os dois. Não lê imagem,
e não serve para agente integrado, porque não há endpoint para responder.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

from verificar import celulas, ler, secoes, variaveis_declaradas

MODELO = "claude-haiku-5-5"


def funcoes(cli):
    """Funções do cliente no formato MCP: descrição = §1 + §2; parâmetros = dicionário."""
    texto = ler(os.path.join(cli, "config", "variaveis.md"))
    cadastro = variaveis_declaradas(texto)[1]
    params = {}
    for linha in texto.split("\n"):
        if not linha.startswith("|"):
            continue
        nome = celulas(linha)[0].strip("`_ ")
        for funcao, param in re.findall(r"`(\w+)`\s*(?:→|->)\s*(?:parâmetro\s*)?`(\w+)`", linha):
            campos = cadastro.get(nome, {})
            esquema = {"type": "string", "description": campos.get("Descrição", "")}
            valores = [v.strip("` ") for v in campos.get("Valor (Regex | Enum)", "").split(",")]
            if campos.get("Tipo", "").strip("` ") == "enum" and len(valores) and "Valores longos" not in valores[0]:
                esquema["enum"] = valores
            params.setdefault(funcao, {})[param] = (esquema, campos.get("Obrigatório", "").strip("` ") == "Sim")
    out = []
    pasta = os.path.join(cli, "ferramentas", "manuais")
    for arq in sorted(os.listdir(pasta)):
        if not arq.endswith(".md"):
            continue
        nome, p = arq[:-3], params.get(arq[:-3], {})
        desc = re.sub(r"^(```\w*|-{3,})\s*$", "", "\n".join(secoes(ler(os.path.join(pasta, arq))).values()), flags=re.M)
        # só o transbordo leva `required`: em função de consulta, o dicionário mistura obrigatoriedade de trilha
        tem_base = os.path.isfile(os.path.join(cli, "ferramentas", "dados", nome + ".json"))
        out.append({"name": nome, "description": desc.strip(), "inputSchema": {
            "type": "object", "properties": {k: v[0] for k, v in p.items()},
            "required": [] if tem_base else [k for k, v in p.items() if v[1]]}})
    return out


def servidor(cli):
    """Servidor MCP mínimo por stdio: devolve o JSON da base, ou "ok" no transbordo."""
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    for linha in sys.stdin:
        m = json.loads(linha)
        if "id" not in m:
            continue
        r = {}
        if m["method"] == "initialize":
            r = {"protocolVersion": m["params"]["protocolVersion"], "capabilities": {"tools": {}},
                 "serverInfo": {"name": "agente", "version": "1"}}
        elif m["method"] == "tools/list":
            r = {"tools": funcoes(cli)}
        elif m["method"] == "tools/call":
            base = os.path.join(cli, "ferramentas", "dados", os.path.basename(m["params"]["name"]) + ".json")
            texto = json.dumps(json.loads(ler(base)), ensure_ascii=False) if os.path.isfile(base) else "ok"
            r = {"content": [{"type": "text", "text": texto}]}
        print(json.dumps({"jsonrpc": "2.0", "id": m["id"], "result": r}, ensure_ascii=False), flush=True)


def turno(tmp, msg, sessao):
    cmd = ["claude", "-p", "--model", MODELO, "--system-prompt-file", os.path.join(tmp, "prompt.txt"), "--tools", "",
           "--mcp-config", os.path.join(tmp, "mcp.json"), "--strict-mcp-config", "--setting-sources", "",
           "--disable-slash-commands", "--allowedTools", "mcp__agente", "--output-format", "stream-json",
           "--verbose", "--max-turns", "8"] + (["--resume", sessao] if sessao else [])
    env = {**os.environ, "MAX_THINKING_TOKENS": "0"}
    env.pop("CLAUDECODE", None)
    p = subprocess.run(cmd, input=msg, capture_output=True, text=True, encoding="utf-8", cwd=tmp, env=env, timeout=300)
    falas, funcs = [], []
    for linha in p.stdout.splitlines():
        try:
            e = json.loads(linha)
        except ValueError:
            continue
        sessao = e.get("session_id", sessao)
        if e.get("type") == "assistant":
            for b in e["message"]["content"]:
                if b["type"] == "text":
                    falas.append("AGENTE: " + b["text"])
                elif b["type"] == "tool_use":
                    nome = b["name"].split("__")[-1]
                    funcs.append(nome)
                    falas.append("FUNÇÃO: %s %s" % (nome, json.dumps(b["input"], ensure_ascii=False)))
        elif e.get("type") == "result" and e.get("is_error"):
            falas.append("ERRO: %s" % str(e.get("result") or e.get("subtype"))[:300])
    return sessao, falas or ["ERRO: " + p.stderr[:300]], funcs


def conversa(tmp, finais, nome, msgs):
    sessao, out = None, ["### " + nome]
    for msg in msgs:
        sessao, falas, funcs = turno(tmp, msg, sessao)
        out += ["USUÁRIO: " + msg] + falas
        if finais & set(funcs):
            out.append("[transbordo: fim da conversa]")
            break
    return "\n".join(out)


def main(cli, arq, vezes):
    cli = os.path.abspath(cli)
    if not os.path.isdir(os.path.join(cli, "ferramentas", "dados")):
        print("Agente integrado (sem ferramentas/dados): não há como simular os endpoints.")
        return 1
    cenarios = json.loads(ler(arq))
    agente = ler(os.path.join(cli, "config", "agente.md"))
    fs = funcoes(cli)
    sem_param = [f["name"] for f in fs if not f["inputSchema"]["properties"]]
    print("Funções: %s\nSem parâmetro no dicionário: %s\n" % ([f["name"] for f in fs], sem_param or "nenhuma"))
    finais = {f["name"] for f in fs if not os.path.isfile(os.path.join(cli, "ferramentas", "dados", f["name"] + ".json"))}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        with open(os.path.join(tmp, "prompt.txt"), "w", encoding="utf-8") as f:
            f.write(agente[max(agente.find("## 1."), 0):])
        with open(os.path.join(tmp, "mcp.json"), "w", encoding="utf-8") as f:
            json.dump({"mcpServers": {"agente": {"command": sys.executable,
                       "args": [os.path.abspath(__file__), "--servidor", cli]}}}, f)
        lista = [("%s #%d" % (n, i + 1), m) for n, m in cenarios.items() for i in range(vezes)]
        with ThreadPoolExecutor(3) as ex:
            for r in ex.map(lambda x: conversa(tmp, finais, *x), lista):
                print(r + "\n", flush=True)
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--servidor":
        servidor(sys.argv[2])
        sys.exit(0)
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) not in (3, 4):
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) == 4 else 1))
