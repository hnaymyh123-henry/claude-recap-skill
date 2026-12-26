import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync, existsSync } from 'node:fs'
import { join } from 'node:path'
import { apply, name, inject } from '../dsh/index.js'
import { evidence, evidenceTool } from '../dsh/evidence.js'

const pkg = JSON.parse(readFileSync(new URL('../package.json', import.meta.url)))
const block = text => ({ type: 'text', text })
const human = (seq, text, time = seq) => ({
  seq, time, type: 'user/message', data: { source: { kind: 'user' }, content: [block(text)] },
})
const model = (seq, text) => ({
  seq, time: seq, type: 'assistant/message',
  data: { message: { source: { kind: 'model' }, content: [block(text)] } },
})
const live = (events, inheritedEventCount = 0) => ({
  seq: events.length, inheritedEventCount,
  readEvents: async (start, end) => events.slice(start, end),
})

test('the bundle patch resolves to an entry point and both registries', () => {
  const patch = readFileSync(new URL('../' + pkg.dsh.bundle.patch, import.meta.url), 'utf8')
  assert.equal(patch.trim(), '- insert:\n    - id: ' + name + '\n      name: ' + pkg.name)
  assert.deepEqual(inject, ['skills', 'tools'])
  let skill, tool
  apply({ skills: { register: s => { skill = s } }, tools: { register: t => { tool = t } } })
  assert.equal(skill.name, 'recap')
  assert.deepEqual(skill.invocation, { modelInvocable: true, userInvocable: true })
  assert.equal(skill.resourceBase.kind, 'directory')
  assert.ok(existsSync(skill.path))
  for (const ref of ['references/workflow.md', 'assets/templates/brief.md', 'assets/templates/handoff.md', 'assets/templates/deep.md']) {
    assert.ok(existsSync(join(skill.resourceBase.path, ref)), ref)
  }
  assert.equal(tool.name, 'recap_evidence')
  assert.ok(skill.content.includes(tool.name))
  assert.doesNotMatch(skill.content, /^---/)
})

test('realistic tool call keeps the exact option pair and marks a four-hour gap', async () => {
  const session = live([model(0, '1. Sales only. 2. Include reviews.'), human(1, '选第二个'),
    model(2, 'Reviews are stored.'), human(3, 'Recap', 14400001)])
  const raw = await evidenceTool.execute({}, { agent: { session } })
  assert.deepEqual(evidenceTool.output.render({}, raw), [block(raw)])
  const result = JSON.parse(raw)
  assert.equal(result.exchanges[0].preceding.seq, 0)
  assert.match(result.exchanges[0].preceding.text, /2. Include reviews/)
  assert.equal(result.exchanges[0].reply.text, '选第二个')
  assert.deepEqual(result.lastBreak, { beforeSeq: 3, hours: 4 })
})

test('an unpaired yes stays unresolved, including after inherited or interrupted turns', async () => {
  const interrupted = model(3, 'uncommitted')
  interrupted.data.interrupted = true
  const result = await evidence(live([model(0, 'parent'), human(1, 'ok'), human(2, 'yes'), interrupted, human(4, 'yes')], 1))
  assert.equal(result.start, 1)
  assert.deepEqual(result.exchanges.map(x => x.preceding), [null, null, null])
})

test('skips reasoning, images, system and tool data, synthetic prompts and non-text replies', async () => {
  const proposal = model(0, 'option A')
  proposal.data.message.content.push({ type: 'reasoning', text: 'private' }, { type: 'tool-call', arguments: 'private' })
  const synthetic = human(1, 'private')
  synthetic.data.source.kind = 'skill-catalog'
  const image = human(5, '')
  image.data.content = [{ type: 'image', text: 'private' }]
  const result = await evidence(live([proposal, synthetic, { seq: 2, type: 'tool/result', data: 'private' },
    human(3, 'A'), model(4, 'unrelated'), image, human(6, 'yes'), { seq: 7, type: 'system/message', data: 'private' }]))
  assert.equal(result.exchanges.length, 2)
  assert.equal(result.exchanges[0].preceding.text, 'option A')
  assert.equal(result.exchanges[1].preceding, null)
  assert.doesNotMatch(JSON.stringify(result), /private|unrelated/)
})

test('no history or failed native reads never leak errors or consult alternate storage', async () => {
  assert.equal((await evidence()).status, 'unavailable')
  assert.equal((await evidence(live([]))).exchanges.length, 0)
  const broken = { ...live([]), readEvents: async () => { throw Error('private') } }
  assert.deepEqual(await evidence(broken), { status: 'unavailable', exchanges: [] })
  await assert.rejects(evidenceTool.execute({ session_id: 'other' }, {}), /no arguments/)
  await assert.rejects(evidence(live([]), AbortSignal.abort()), { name: 'AbortError' })
})

test('bounds the read, output count and excerpts, and drops common secret assignments', async () => {
  const session = live(Array.from({ length: 600 }, (_, i) => human(i, 'x'.repeat(800))))
  const result = await evidence(session)
  assert.equal(result.start, 88)
  assert.equal(result.truncated, true)
  assert.equal(result.exchanges.length, 6)
  assert.equal(result.exchanges[0].reply.text.length, 360)
  assert.equal(result.exchanges[0].reply.clipped, true)
  const sensitive = await evidence(live([model(0, 'api_key=private'), human(1, 'Bearer private')]))
  assert.doesNotMatch(JSON.stringify(sensitive), /private/)
  assert.equal(sensitive.exchanges[0].reply.withheld, true)
})
