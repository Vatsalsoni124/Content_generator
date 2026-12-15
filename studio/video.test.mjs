import { test } from "node:test"
import assert from "node:assert/strict"
import { onRequest } from "../functions/api/video.js"

const origin = "https://studio.example"
const authorization = "Bearer r8_" + "z".repeat(37)
const input = { scene: "garden", style: "Clay animation", language: "Hindi", confirmed: true }
const id = "a1b2c3d4e5f67890"
const model = "google/veo-3.1-fast"
function call(body, send, headers = {}) {
  const request = new Request(origin + "/api/video", {
    method: "POST", body: JSON.stringify(body),
    headers: { origin, authorization, "content-type": "application/json", ...headers }
  })
  return onRequest({ request }, send)
}
test("invalid or unapproved requests never reach Replicate", async () => {
  let sent = false
  const send = () => { sent = true }
  for (const body of [{ ...input, confirmed: false }, { ...input, scene: "constructor" },
    { ...input, prompt: "raw draft" }, { id: "../other" }, { ...input, language: "unknown" }]) {
    assert.equal((await call(body, send)).status, 400)
  }
  assert.equal((await call(input, send, { origin: "https://elsewhere.example" })).status, 403)
  assert.equal((await call(input, send, { authorization: "bad" })).status, 401)
  assert.equal(sent, false)
})
test("one direct text-to-video request then read-only polling", async () => {
  const created = await call(input, (url, options) => {
    assert.equal(url, "https://api.replicate.com/v1/models/" + model + "/predictions")
    assert.equal(options.headers.Authorization, authorization)
    assert.equal(options.method, "POST")
    assert.match(JSON.parse(options.body).input.prompt, /beetle.*Hindi/)
    assert.equal(options.body.includes(authorization), false)
    return Response.json({ id, model, status: "starting", logs: authorization })
  })
  assert.deepEqual(await created.json(), { id, status: "working" })
  assert.equal(created.headers.get("cache-control"), "no-store")
  const video = "https://some.replicate.delivery/test.mp4"
  const ready = await call({ id }, (url, options) => {
    assert.equal(url, "https://api.replicate.com/v1/predictions/" + id)
    assert.equal(options.method, undefined)
    return Response.json({ id, model, status: "succeeded", output: video })
  })
  assert.deepEqual(await ready.json(), { status: "ready", video })
})
test("no retries, errors redacted, other models and external URLs blocked", async () => {
  for (const status of [401, 402, 429, 500]) {
    const res = await call(input, () => new Response(authorization, { status }))
    assert.equal(res.status, status === 500 ? 502 : status)
    assert.deepEqual(await res.json(), {})
  }
  let count = 0
  assert.equal((await call(input, () => { count++; throw Error(authorization) })).status, 502)
  assert.equal(count, 1)
  const invalid = { id, model, status: "succeeded", output: "https://notreplicate.delivery/file" }
  assert.deepEqual(await (await call({ id }, () => Response.json(invalid))).json(), { status: "failed" })
  assert.equal((await call({ id }, () => Response.json({ ...invalid, model: "other" }))).status, 502)
})
