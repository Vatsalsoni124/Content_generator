// Cloudflare Pages Function. The local server uses the same request handler.
const model = "google/veo-3.1-fast"
const scenes = {
  canyon: "A small animated traveller hums three notes in a sunset canyon. A distant observatory answers with three pulses of warm light.",
  reef: "An amber fish follows a melody through a coral garden and helps a little whale reunite with its family.",
  garden: "A curious green beetle waters a seed. A flower slowly opens and shelters the beetle from a gentle shower.",
  sky: "A tiny blue cloud learns to make a rainbow by sharing raindrops with the morning sun.",
}
const styles = ["Clay animation", "Watercolour animation", "Paper cutout animation", "3D animation"]
const languages = ["English", "Hindi"]
const jobId = /^[a-z0-9]{10,64}$/
const reply = (data, status = 200) => Response.json(data, {
  status, headers: { "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff" },
})

export async function onRequest({ request }, send = fetch) {
  const url = new URL(request.url)
  if (url.protocol !== "https:" && !["localhost", "127.0.0.1"].includes(url.hostname)) return reply({}, 403)
  if (request.method === "GET") return reply({ scenes, styles, languages })
  if (request.method !== "POST" || request.headers.get("origin") !== url.origin ||
      request.headers.get("content-type") !== "application/json") return reply({}, 403)
  const authorization = request.headers.get("authorization") || ""
  if (!/^Bearer r8_[a-zA-Z0-9_-]{37}$/.test(authorization)) return reply({}, 401)
  if (Number(request.headers.get("content-length")) > 1024) return reply({}, 413)
  const data = await request.json().catch(() => null)
  if (!data || typeof data !== "object") return reply({}, 400)
  const { id, scene, style, language, confirmed } = data
  const poll = Object.hasOwn(data, "id")
  if (poll) {
    if (Object.keys(data).length !== 1 || typeof id !== "string" || !jobId.test(id)) return reply({}, 400)
  } else if (Object.keys(data).length !== 4 || confirmed !== true || typeof scene !== "string" ||
      !Object.hasOwn(scenes, scene) || !styles.includes(style) || !languages.includes(language)) {
    return reply({}, 400)
  }
  const endpoint = poll ? "predictions/" + id : "models/" + model + "/predictions"
  const options = {
    headers: { Authorization: authorization, "Content-Type": "application/json" },
    redirect: "error", signal: AbortSignal.timeout(20000),
  }
  if (!poll) {
    options.method = "POST"
    const prompt = style + ". One continuous gentle scene for ages 4–7. " + scenes[scene] +
      " Warm lighting, expressive original characters, smooth camera motion. Soft music and a short adult narrator line in " +
      language + ". No real people, logos, text, or scary imagery."
    options.body = JSON.stringify({ input: { prompt } })
  }
  try {
    const response = await send("https://api.replicate.com/v1/" + endpoint, options)
    if (!response.ok) return reply({}, [401, 402, 403, 429].includes(response.status) ? response.status : 502)
    const job = await response.json()
    if (job.model !== model || typeof job.id !== "string" || !jobId.test(job.id) ||
        (poll && job.id !== id)) return reply({}, 502)
    if (["starting", "processing", "queued"].includes(job.status)) return reply({ id: job.id, status: "working" })
    if (job.status === "succeeded" && typeof job.output === "string") {
      const file = new URL(job.output)
      if (file.protocol === "https:" && /(^|\.)replicate\.delivery$/.test(file.hostname) &&
          !file.username && !file.password && !file.port) return reply({ status: "ready", video: file.href })
    }
    return reply({ status: "failed" })
  } catch {
    // Never relay provider errors, prompts or headers. Never repeat a paid submission.
    return reply({}, 502)
  }
}
