// Confere a entrada do opencode sem abrir o programa. Uso: node evals/opencode.mjs
import assert from "node:assert/strict"
import fs from "node:fs"
import plugin, { carregar, comPedido } from "../index.js"

const skills = new Map(), comandos = new Map(), enviados = []
await plugin.setup({
  skill: { transform: (f) => f({ add: (s) => skills.set(s.id, s), update: (id, g) => g(skills.get(id)) }) },
  command: { transform: (f) => f({ add: (c) => comandos.set(c.name, c) }) },
  session: { prompt: (p) => enviados.push(p) },
})
const pastas = fs.readdirSync(new URL("../skills", import.meta.url)).filter((p) => p.startsWith("agv-"))
assert.deepEqual([...skills.keys()].sort(), pastas.sort())
assert.deepEqual([...comandos.keys()].sort(), pastas.sort())
for (const s of skills.values()) assert.ok(s.autoinvoke === false && s.description && !s.content.includes("\n---\nname:"), s.id)

const pedido = "Clinica X, R$100 e $& no texto"
for (const c of comandos.values()) await c.execute({ sessionID: "s", delivery: "queue", prompt: { text: pedido } })
for (const e of enviados) assert.ok(e.text.includes(pedido) && !e.text.includes("$ARGUMENTS"))
assert.equal(comPedido("a $ARGUMENTS b", "$&"), "a $& b")
console.log(`opencode: ok (${carregar().length} skills e comandos)`)
