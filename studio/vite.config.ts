import tailwindcss from "@tailwindcss/vite"
import { defineConfig } from "vite"
import { fileURLToPath } from "node:url"

export default defineConfig(({ command }) => ({
  plugins: [tailwindcss()],
  publicDir: command === "serve" ? "../website/studio-assets" : false,
  resolve: { alias: { "@": fileURLToPath(new URL(".", import.meta.url)) } },
  define: command === "build" ? { "process.env.NODE_ENV": JSON.stringify("production") } : {},
  build: {
    outDir: "../website/studio-assets",
    emptyOutDir: false,
    lib: {
      entry: "storyboard.tsx",
      name: "StudioStoryboard",
      formats: ["iife"],
      fileName: () => "storyboard.js",
      cssFileName: "storyboard"
    }
  }
}))
