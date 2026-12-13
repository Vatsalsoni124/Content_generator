const storyboardScenes = document.querySelector("#storyboard-scenes");
const scenes = storyboardScenes ? JSON.parse(storyboardScenes.textContent) : [
  {title: "The reef wakes", en: "A little fish hears a song across the reef.", hi: "एक छोटी मछली रीफ़ के पार एक गीत सुनती है।"},
  {title: "The call", en: "The fish follows the sound and finds a little whale.", hi: "मछली आवाज़ के पीछे जाती है और उसे एक छोटी व्हेल मिलती है।"},
  {title: "A trail of light", en: "Three jellyfish light a path through the garden.", hi: "तीन जेलीफ़िश बगीचे में रास्ता रोशन करती हैं।"},
  {title: "Home together", en: "The whale hears its mother answer and swims home.", hi: "व्हेल अपनी माँ की आवाज़ सुनकर घर की ओर तैरती है।"},
];
const headings = {
  studio: ["From first idea", "to final frame."],
  screening: ["See the story", "take shape."],
  storybook: ["Small stories.", "A whole world."],
  control: ["Your animation", "workspace."],
};
const designButtons = [...document.querySelectorAll("[data-design-choice]")];
const languageButtons = [...document.querySelectorAll("[data-lang]")];
const stage = document.querySelector("#stage");
const caption = document.querySelector("#caption");
const motion = document.querySelector("#motion");
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
const list = document.querySelector(".scenes");
let active = 0;
let language = "en";
let playing = false;

function updateCaption() {
  caption.lang = language;
  caption.textContent = scenes[active][language];
}

function selectScene(index) {
  active = index;
  stage.dataset.scene = index;
  document.querySelector("#stage-title").textContent = scenes[index].title;
  document.querySelector("#stage-count").textContent = `0${index + 1} / 04`;
  const time = seconds => `00:${String(seconds).padStart(2, "0")}`;
  document.querySelector("#stage-time").textContent = `${time(index * 6)} – ${time((index + 1) * 6)}`;
  list.querySelectorAll("button").forEach((button, i) => button.setAttribute("aria-pressed", i === index));
  updateCaption();
}

scenes.forEach(({title}, index) => {
  const item = document.createElement("li");
  const button = document.createElement("button");
  button.type = "button";
  button.innerHTML = `<span class="scene-number">0${index + 1}</span><span>${title}</span>`;
  button.addEventListener("click", () => selectScene(index));
  item.append(button);
  list.append(item);
});
languageButtons.forEach(button => button.addEventListener("click", () => {
  language = button.dataset.lang;
  languageButtons.forEach(item => item.setAttribute("aria-pressed", item === button));
  updateCaption();
}));

function setMotion(value) {
  playing = value && !reducedMotion.matches;
  stage.dataset.playing = playing;
  motion.setAttribute("aria-pressed", playing);
  motion.textContent = playing ? "Pause motion" : "Play motion";
  motion.hidden = reducedMotion.matches;
}
motion.addEventListener("click", () => setMotion(!playing));
reducedMotion.addEventListener("change", () => setMotion(false));

function selectDesign(design) {
  if (!Object.hasOwn(headings, design)) return;
  document.documentElement.dataset.design = design;
  const [first, second] = headings[design];
  const title = document.querySelector("#title");
  title.replaceChildren(first + " ", document.createElement("br"), second);
  designButtons.forEach(button => button.setAttribute("aria-pressed", button.dataset.designChoice === design));
  const url = new URL(location.href);
  url.searchParams.set("design", design);
  history.replaceState(null, "", url);
}
designButtons.forEach(button => button.addEventListener("click", () => selectDesign(button.dataset.designChoice)));
if (designButtons.length) selectDesign(new URLSearchParams(location.search).get("design") || "studio");
selectScene(0);
setMotion(false);
