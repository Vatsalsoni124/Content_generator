(() => {
  const get = id => document.getElementById(id)
  const form = get("video-form")
  const status = get("video-status")
  const token = get("token")
  const scene = get("scene")
  const file = get("file")
  const result = get("result")
  const endpoint = "/api/video"
  let busy = false
  const clear = () => {
    token.value = ""
    get("pay").checked = false
  }
  window.addEventListener("pagehide", clear)
  const options = { cache: "no-store", credentials: "omit", redirect: "error", referrerPolicy: "no-referrer" }
  async function setup() {
    if (!window.isSecureContext || location.protocol === "file:") throw Error()
    const response = await fetch(endpoint, { ...options, signal: AbortSignal.timeout(8000) })
    if (!response.ok) throw Error()
    const catalog = await response.json()
    const titles = { canyon: "The Signal at Dusk", reef: "A Song in the Reef", garden: "The Beetle’s Garden", sky: "A Rainbow Lesson" }
    for (const key of Object.keys(catalog.scenes)) scene.add(new Option(titles[key], key))
    for (const style of catalog.styles) get("art").add(new Option(style))
    for (const language of catalog.languages) get("voice").add(new Option(language))
    const update = () => { get("scene-summary").textContent = catalog.scenes[scene.value] }
    scene.value = document.querySelector(".rmc-card.reef") ? "reef" : "canyon"
    scene.addEventListener("change", update)
    update()
    form.hidden = false
    status.textContent = ""
  }
  setup().catch(() => {
    status.textContent = "Video generation needs the Studio backend. This static preview cannot accept keys."
    if (location.hostname === "127.0.0.1" || location.protocol === "file:") {
      const link = document.createElement("a")
      link.href = "http://127.0.0.1:8788/studio.html#generate"
      link.textContent = "Open local video studio ↗"
      status.append(" ", link)
    }
  })
  form.addEventListener("submit", async event => {
    event.preventDefault()
    if (busy || form.hidden || !form.reportValidity()) return
    busy = true
    let key = token.value
    clear()
    for (const el of form.elements) el.disabled = true
    file.hidden = result.hidden = true
    result.removeAttribute("src")
    result.load()
    file.removeAttribute("href")
    status.textContent = "Submitting one paid request…"
    let body = { scene: scene.value, style: get("art").value, language: get("voice").value, confirmed: true }
    const deadline = Date.now() + 600000
    try {
      while (Date.now() < deadline) {
        const response = await fetch(endpoint, {
          ...options, method: "POST", signal: AbortSignal.timeout(25000),
          headers: { Authorization: "Bearer " + key, "Content-Type": "application/json" },
          body: JSON.stringify(body),
        })
        if (!response.ok) {
          status.textContent = ({
            401: "Check your Replicate token.", 402: "Check your Replicate billing balance.",
            403: "Access denied. Check your token and model access.", 429: "Rate limited. Wait before trying again.",
          })[response.status] || "Could not confirm generation."
          status.textContent += " Check job history before submitting again."
          return
        }
        const job = await response.json()
        if (job.status === "ready") {
          file.href = result.src = job.video
          file.hidden = result.hidden = false
          status.textContent = "Private preview ready. Save it before the link expires. Safety and rights checks are incomplete. Do not publish."
          return
        }
        if (job.status !== "working" || !job.id) {
          status.textContent = "No video available. Check the job in Replicate."
          return
        }
        status.textContent = "Generating your clip… Keep this tab open. Closing it won’t cancel billing."
        body = { id: job.id }
        await new Promise(resolve => setTimeout(resolve, 5000))
      }
      status.textContent = "Still waiting. Check Replicate job history before starting another clip."
    } catch {
      status.textContent = "Connection interrupted. Check Replicate job history before starting another clip."
    } finally {
      key = ""
      busy = false
      for (const el of form.elements) el.disabled = false
    }
  })
})()
