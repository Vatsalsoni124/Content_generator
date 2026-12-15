import { onRequest } from "./api/video.js"

export default {
  async fetch(request, env) {
    if (new URL(request.url).pathname.startsWith("/api/")) {
      return onRequest({ request })
    }
    return env.ASSETS.fetch(request)
  },
}
