# Studio storyboard

Open [Studio](../website/studio.html) directly or serve `website` on localhost. Choose Canyon or Reef. Switching samples preserves the draft until you select Load example. Hover, focus, or tap the card for captions and scene controls. The arrow keys move between scenes. Escape closes the preview. Play preview advances every six seconds. Canyon uses four photographs and Reef uses four views of the original illustration. These samples never enter the video pipeline.

## Build

Studio uses two aligned columns above 925 CSS pixels and stacks the storyboard below the form on smaller screens. Check both the full card and its expanded captions at short laptop heights when adjusting form spacing.

When updating `website/studio.css` or `website/studio.js`, change the corresponding `?v=` value in `website/studio.html` so returning browsers fetch the matching file. The original unversioned URLs can still be cached from the dark Studio prototype.

Run these commands from the repository root with Node 22.12+ or Node 24.

```sh
npm --prefix studio ci
npm --prefix studio run build
python -m http.server 8765 --bind 127.0.0.1 --directory website
```

Visit [Studio on localhost](http://127.0.0.1:8765/studio.html). Use `npm --prefix studio run watch` for automatic rebuilds. The separate `npm --prefix studio run demo` runs the supplied book example. Both previews use local photographs and the bundled Geist font.

## Integration decision

Keep React confined to the storyboard in `website/studio.html`. Vite builds a classic script and stylesheet into `website/studio-assets` so existing local file links work without a development server. Commit these outputs with source changes. The draft form stays in `website/studio.js`. No landing page entry point, stylesheet, or script is rewritten by this build.

The Studio project root is `studio/`. The supplied [component](components/ui/reading-morph-card.tsx) and [demo](demo.tsx) use the shadcn convention `@/components/ui`. This directory keeps reusable components separate from the story, timing, translations and other app data in `storyboard.tsx`. React hooks manage the preview without a context provider. The shared class helper lives in `lib/utils.ts`. Tailwind v4 reads `globals.css` through its Vite plugin. The build omits the global CSS reset to preserve Studio's form styles.

The TypeScript, Tailwind and shadcn paths are already configured in this checkout. To start a separate project from scratch, run `npx shadcn@latest init -t vite` in an empty directory, choose TypeScript, and follow the [Vite setup](https://ui.shadcn.com/docs/installation/vite). In this project, run `npx shadcn@latest add <component>` from `studio/` for any further components.

## Assets

The preview uses four locally stored Unsplash photographs.

1. [Slava Jamm, sandstone canyon](https://unsplash.com/photos/person-in-dark-cloak-stands-in-glowing-orange-sandstone-canyon-M9sMy9LTHMM)
2. [Dave Meckler, Monument Valley at sunset](https://unsplash.com/photos/monument-valley-butte-at-sunset-with-colorful-sky-EEw3cLdR4L8)
3. [Jan Baborák, radio telescope](https://unsplash.com/photos/a-satellite-dish-sitting-on-top-of-a-hill-under-a-night-sky-filled-with-stars-N3lYNg4X73o)
4. [Kelly Zhang, Lick Observatory](https://unsplash.com/photos/a-telescope-on-a-hill-at-night-with-stars-in-the-sky-5SqTxWX-IRw)

The font and library licenses accompany the built assets. Use the Studio sample as a local preview. No rights to publish generated films are implied.
