# 0013 · Paid private video preview

The owner requested bring-your-own-key generation. Keep this opt-in exception separate from the free pipeline. One explicit authorization requests one direct text-to-video clip. No automatic retries, fallback, publishing, or eligibility for production drafts. No real payment or provider call is part of the tests.

## Run

Use Node 24. From the repository root run `npm --prefix studio run serve` and visit [Studio](http://127.0.0.1:8788/studio.html#generate). Choose a scene, style and narration language. Read the live model rate and terms, use a dedicated token for a funded Replicate account, approve one charge and select Generate paid clip. Revoke the token on Replicate after use. Anyone with the output link can access the clip. Save the clip promptly. [API inputs, outputs and logs expire after one hour by default](https://replicate.com/docs/topics/predictions/data-retention).

The local server binds only to loopback. Static servers cannot process keys. For a reviewed private deployment, [Cloudflare Pages Functions](https://developers.cloudflare.com/pages/functions/get-started/) discovers `functions/api/video.js` at repository root with `website` as the static output. Do not upload local private reels. Before allowing external users, confirm provider credential handling and model terms, require trusted HTTPS hosting, access control and rate limits, disable request and authorization logging at all layers and review privacy obligations. Never put a shared key in the site. The app has no user accounts or hosted credential vault.

## Provider boundary

The browser gets approved choices from GET /api/video. A same-origin POST uses the creator's [Replicate token](https://replicate.com/docs/topics/security/api-tokens) in Authorization. The backend sees the token on each request and forwards it only to api.replicate.com. The application keeps no token records. The browser keeps the token in memory while polling. Do not use an untrusted host or a browser that saves the token.

The backend sends one fixed-model [official prediction](https://replicate.com/docs/topics/models/official-models/) with only a server-composed prompt. [Veo 3.1 Fast](https://replicate.com/google/veo-3.1-fast) supports direct video and native audio. Duration, audio, size and billing use provider defaults. Language is a prompt request, not verified speech. Check the linked pricing before each use. No free quota is assumed. [Standard limits](https://replicate.com/docs/topics/predictions/rate-limits) are 600 creates and 3,000 other requests per minute with additional account restrictions. [Provider terms](https://replicate.com/terms) and third-party terms apply. No commercial or redistribution clearance is assumed.

Poll the [prediction endpoint](https://replicate.com/docs/reference/http) every five seconds for up to ten minutes. Accept only matching model and ID and HTTPS Replicate delivery links. The provider may continue charging after disconnect. On timeout, failed generation or uncertain submission check the provider history before starting another job. No refunds or cancellation are implied.

Only predefined original scenes, styles and language requests are accepted. Arbitrary prompts, child data, reference uploads, cloned voices and external endpoints are excluded. No automatic output safety, rights or modality certification exists. Keep all outputs private. Do not publish.

Run `node --test studio/video.test.mjs` for offline provider tests using an injected HTTP transport.
