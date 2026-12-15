import { useEffect, useState } from "react"
import { createRoot } from "react-dom/client"
import ReadingMorphCard from "@/components/ui/reading-morph-card"
import { cn } from "@/lib/utils"
import "./globals.css"

const scenes = [
  {
    src: "studio-assets/canyon.webp",
    alt: "A lone traveller in a glowing sandstone canyon.",
    name: "The call",
    en: "As the sun sets, a traveller hears three notes echo through the canyon.",
    hi: "सूरज ढलते ही एक मुसाफ़िर को घाटी में तीन सुर गूँजते सुनाई देते हैं।",
  },
  {
    src: "studio-assets/mesa.webp",
    alt: "A tall mesa silhouetted against the sunset.",
    name: "Across the valley",
    en: "She follows the melody past the last sunlit cliffs. A tiny light blinks in time with the notes.",
    hi: "वह धुन के पीछे चट्टानों के पार जाती है। सुरों की ताल पर एक छोटी सी रोशनी टिमटिमाती है।",
  },
  {
    src: "studio-assets/signal.webp",
    alt: "A radio telescope pointing at the Milky Way.",
    name: "The relay",
    en: "The light comes from an old radio telescope. She hums the three notes back and the dish turns toward the stars.",
    hi: "रोशनी एक पुरानी रेडियो दूरबीन से आ रही है। वह तीन सुर गुनगुनाती है और दूरबीन तारों की ओर मुड़ जाती है।",
  },
  {
    src: "studio-assets/observatory.webp",
    alt: "A white observatory on a hill beneath a starry sky.",
    name: "The reply",
    en: "Across the valley, the observatory answers with three new notes. Together they finish the song.",
    hi: "घाटी के उस पार की वेधशाला तीन नए सुरों से जवाब देती है। दोनों मिलकर गीत पूरा करते हैं।",
  },
]
const seconds = 6
const stats = [
  { value: String(scenes.length).padStart(2, "0"), label: "Scenes" },
  { value: scenes.length * seconds + " sec", label: "Duration" },
  { value: "EN / HI", label: "Captions" },
  { value: "Story", label: "Format", restOnly: true },
]

function Storyboard() {
  const [language, setLanguage] = useState<"en" | "hi">("en")
  const [index, setIndex] = useState(0)
  const [playing, setPlaying] = useState(false)
  const scene = scenes[index]
  useEffect(() => {
    const onVisibilityChange = () => { if (document.hidden) setPlaying(false) }
    document.addEventListener("visibilitychange", onVisibilityChange)
    return () => document.removeEventListener("visibilitychange", onVisibilityChange)
  }, [])

  return (
    <>
      <div className="flex items-center justify-between gap-2">
        <h2 className="label" id="board-title">Sample storyboard</h2>
        <div className="flex" role="group" aria-label="Caption language">
          {(["en", "hi"] as const).map(lang =>
            <button key={lang} type="button" data-lang={lang}
              className={cn("language", lang === language && "selected")}
              aria-label={lang === "en" ? "English" : "Hindi"}
              aria-pressed={lang === language}
              onClick={() => setLanguage(lang)}>
              {lang.toUpperCase()}
            </button>
          )}
        </div>
      </div>
      <ReadingMorphCard
        title="The Signal at Dusk"
        author={`Scene 0${index + 1} · ${scene.name}`}
        synopsis={scene[language]}
        synopsisLang={language}
        scenes={scenes}
        stats={stats}
        roleDescription="storyboard"
        resumeLabel={playing ? "Pause preview" : "Play preview"}
        onResume={() => setPlaying(value => !value)}
        onSceneChange={setIndex}
        advanceMs={playing ? seconds * 1000 : undefined}
        fontHref={null}
        width="100%"
        height="clamp(485px, 63svh, 600px)"
      />
    </>
  )
}

createRoot(document.getElementById("storyboard")!).render(<Storyboard />)
