// Entrada do plugin para o opencode 2.0.4 ou mais novo. O Claude Code e o Antigravity não usam este arquivo.
// Registra cada pasta skills/agv-* como skill (@agv-...) e como comando (/agv-... <cliente> [material]).
import fs from "node:fs"
import path from "node:path"
import { fileURLToPath } from "node:url"

const RAIZ = path.join(path.dirname(fileURLToPath(import.meta.url)), "skills")

export function carregar(raiz = RAIZ) {
  return fs
    .readdirSync(raiz)
    .filter((id) => id.startsWith("agv-") && fs.existsSync(path.join(raiz, id, "SKILL.md")))
    .map((id) => {
      const arquivo = path.join(raiz, id, "SKILL.md")
      const [, cabecalho, corpo] = fs.readFileSync(arquivo, "utf8").match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n([\s\S]*)$/)
      return {
        id,
        arquivo,
        descricao: cabecalho.match(/^description:\s*(.+?)\s*$/m)[1],
        soPorPedido: /^disable-model-invocation:\s*true\s*$/m.test(cabecalho),
        corpo: `Diretório desta skill: ${path.dirname(arquivo)}\n\n${corpo}`,
      }
    })
}

// Função no replace: "$" no material do cliente não pode virar padrão de substituição.
export const comPedido = (corpo, pedido) => corpo.replace(/\$ARGUMENTS/g, () => pedido)

export default {
  id: "agent-builder",
  async setup(ctx) {
    const skills = carregar()
    await ctx.skill.transform((editor) => {
      for (const s of skills) {
        editor.add({ id: s.id, name: s.id, description: s.descricao, path: s.arquivo, content: s.corpo })
        if (s.soPorPedido) editor.update(s.id, (skill) => { skill.autoinvoke = false })
      }
    })
    await ctx.command.transform((editor) => {
      for (const s of skills) {
        editor.add({
          name: s.id,
          description: s.descricao,
          execute: ({ sessionID, prompt, delivery }) =>
            ctx.session.prompt({ ...prompt, sessionID, delivery, text: comPedido(s.corpo, prompt.text) }),
        })
      }
    })
  },
}
