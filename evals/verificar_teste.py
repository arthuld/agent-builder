# -*- coding: utf-8 -*-
"""Teste do verificar.py: um agente integrado mínimo passa limpo, e cada defeito posto nele é acusado.

Uso: python evals/verificar_teste.py  (da raiz do repositório). Rodar depois de mexer no verificar.py.
"""
import contextlib
import importlib.util
import io
import os
import sys
import tempfile

AGENTE = """## 1. Perfil do Agente Virtual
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
"""
VARIAVEIS = """## Repassadas de um retorno
| Nome | Tipo | Obrigatório | Valor (Regex \\| Enum) | Descrição |
| --- | --- | --- | --- | --- |
| ATENDIMENTO_ID | string | Sim | — | Número devolvido pela gravação. |

## Funções e origem
| Nome | Funções | Origem |
| --- | --- | --- |
| ATENDIMENTO_ID | `anexar_pedido` → `atendimento`; `buscar_preparo` → `atendimentos` | gravação |
"""
MANUAL = "## 1. Objetivo da Função\n%s\n---\n## 2. Condições de Execução\nPré-requisitos: ATENDIMENTO_ID.\n"
ARQUIVOS = {
    "config/agente.md": AGENTE,
    "config/variaveis.md": VARIAVEIS,
    "config/clienteinfo.json": '[{"informacoes": []}]',
    "ferramentas/manuais/anexar_pedido.md": MANUAL % "Anexa o pedido.",
    "ferramentas/manuais/buscar_preparo.md": MANUAL % "Busca o preparo.",
    "ferramentas/endpoints/anexar_pedido.json": '{"url": "http://127.0.0.1/clinuxWebSinergia/x"}',
}
DEFEITOS = [  # (arquivo, trecho, no lugar dele, o que o verificador tem de dizer)
    ("config/agente.md", "Posso ajudar apenas com o atendimento", "Não posso", "Proteção contra Manipulação"),
    ("config/agente.md", "Lista com todos os itens devolvidos.", "Lista numerada, até 5, os mais próximos.", "lista de retorno cortada"),
    ("config/agente.md", "com o link na linha Preparo", "e o link do preparo na próxima mensagem", "preparo em mensagem separada"),
    ("config/agente.md", "`anexar_pedido`; depois `buscar_preparo`", "`buscar_preparo`; depois `anexar_pedido`", "anexar e depois buscar o preparo"),
    ("config/agente.md", "Assistente da", "«exame» Assistente da", "marca do modelo"),
    ("config/agente.md", "Assistente da Clínica Fictícia", "Assistente da {clínica}", "marca do modelo"),
    ("ferramentas/manuais/anexar_pedido.md", "Anexa o pedido.", "[PERGUNTAR]", "marca do modelo"),
]


def roda(troca=None):
    spec = importlib.util.spec_from_file_location("verificar", "skills/agv-auditoria/verificar.py")
    v = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v)
    with tempfile.TemporaryDirectory() as d:
        for nome, texto in ARQUIVOS.items():
            if troca and troca[0] == nome:
                assert troca[1] in texto, "o trecho do defeito não existe no agente: %r" % troca[1]
                texto = texto.replace(troca[1], troca[2])
            os.makedirs(os.path.dirname(os.path.join(d, nome)), exist_ok=True)
            io.open(os.path.join(d, nome), "w", encoding="utf-8").write(texto)
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            v.main(d)
    return v, saida.getvalue()


sys.stdout.reconfigure(errors="replace")
v, limpo = roda()
assert "FALHA" not in limpo, limpo
for falso in ("ênfase", "telefone", "negativa", "ausente do card"):  # avisos que já saíram em agente certo
    assert falso not in limpo, limpo
_, cadastro, _ = v.variaveis_declaradas(VARIAVEIS)
funcoes = v.esquema(VARIAVEIS, cadastro)
assert set(funcoes) == {"anexar_pedido", "buscar_preparo"} and '"required":["atendimento"]' in funcoes["anexar_pedido"], funcoes
for defeito in DEFEITOS:
    falhas = [l for l in roda(defeito)[1].split("\n") if l.startswith("FALHA")]
    assert len(falhas) == 1 and defeito[3] in falhas[0], (defeito, falhas)
print("verificar_teste: ok (%d defeitos acusados)" % len(DEFEITOS))
