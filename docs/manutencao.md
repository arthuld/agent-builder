# Manutenção

## Editar uma skill e republicar

Editar skill é editar `skills/<nome>/SKILL.md` **neste repositório**. Uma cópia local em
`.claude/skills/` não tem efeito nenhum no que roda.

**A versão sobe em três arquivos juntos**, um por programa. O `python evals/sincronia.py` acusa se divergirem, e também se a
versão de uma skill não estiver nas tabelas do `README.md` e do `docs/validacao.md`:

| Arquivo | Quem lê |
|---|---|
| `.claude-plugin/plugin.json` | Claude Code |
| `.antigravity-plugin/plugin.json` | Antigravity (`agy plugin validate .` confere) |
| `package.json` | opencode, que entra pelo `index.js` e registra cada `skills/agv-*` como skill e como comando |

O `verificar.py` é o mesmo arquivo em seis skills: mexeu numa cópia, copie para as outras e rode
`python evals/verificar_teste.py` e `python evals/simular_teste.py`: o simulador lê os parâmetros das funções por ele.

Mexeu no `relatorio_html.py`, rode `python skills/agv-relatorio-homolog/relatorio_html.py --teste` e olhe o PDF de um relatório
com menu e de um sem: quebra de página só aparece no resultado.

O `agy` carrega só os primeiros 24.000 bytes de uma skill. O aviso no topo de cada `SKILL.md` manda ler o resto, então
não o remova. Para testar o `index.js`: `node evals/opencode.mjs`.

No Claude Code, commit e push sozinhos **não** bastam: o marketplace é um clone git em cache, e sem atualizá-lo o
install continua servindo o commit antigo:

```bash
git push origin main
```

```bash
claude plugin marketplace update agent-builder
```

```bash
claude plugin update agent-builder
```

Depois, **reiniciar**. A CLI avisa *"Restart to apply changes"*, e a sessão em curso segue com a versão
velha até lá.

**Sintoma de que faltou republicar:** a skill que roda divergiu da fonte. Para conferir:

```bash
diff -rq --strip-trailing-cr skills ~/.claude/plugins/cache/agent-builder/agent-builder/<versão>/skills
```

O `--strip-trailing-cr` não é opcional: sem ele **todo** arquivo aparece como diferente, por causa de
CRLF, e o diagnóstico real se perde no ruído.

> `.agents/skills/` é espelho local para os runtimes que descobrem por diretório, e é gitignored. `git add`
> nele falha, e dentro de um `&&` isso aborta o commit inteiro.

---

## Atualizar os gráficos do README

Os números ficam no topo de `assets/gerar.py`. Edite e rode:

```bash
python assets/gerar.py
```

- **Tokens ao disparar:** `tiktoken` (`o200k_base`) sobre o `SKILL.md` e os arquivos de apoio da skill.
- **Tokens por sessão:** `claude plugin details agent-builder`, linha *Always-on*.
- **Verificador:** o trecho é gerado da saída real. Se o texto do `verificar.py` mudar, o script avisa.
- **Sincronia:** o total em "Resultados", no README, é o número que `python evals/sincronia.py` imprime.
- **Testes:** só entra resultado que teve comparação, e o total de execuções vai junto.
