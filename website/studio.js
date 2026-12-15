const draftForm = document.querySelector("#draft-form");
const statusText = document.querySelector("#draft-status");
let savedDraft;

function updateLength() {
  const idea = draftForm.elements.idea;
  document.querySelector("#length").textContent = idea.value.length + " / " + idea.maxLength;
}
draftForm.elements.idea.addEventListener("input", updateLength);
updateLength();

draftForm.addEventListener("submit", event => {
  event.preventDefault();
  const fields = new FormData(draftForm);
  const title = fields.get("title").trim();
  const idea = fields.get("idea").trim();
  if (!title || !idea) {
    statusText.textContent = "Enter a project title and story idea before saving.";
    return;
  }
  const language = fields.get("language");
  savedDraft = {
    title,
    idea,
    languages: language === "en-hi" ? ["en", "hi"] : [language],
    prototype: true,
  };
  document.querySelector("#saved-title").textContent = title;
  document.querySelector("#saved-idea").textContent = idea;
  document.querySelector("#saved-draft").hidden = false;
  statusText.textContent = "Draft saved in this tab. Download it to keep a copy.";
});

document.querySelector("#load-example").addEventListener("click", () => {
  draftForm.elements.title.value = document.querySelector("#story-title").textContent;
  draftForm.elements.idea.value = "A rover tracks a signal across a canyon and helps a stranded weather station send a report back to base.";
  draftForm.elements.language.value = "en-hi";
  updateLength();
  draftForm.elements.title.focus();
});

document.querySelector("#download-draft").addEventListener("click", () => {
  if (!savedDraft) return;
  const data = new Blob([JSON.stringify(savedDraft, null, 2) + "\n"], { type: "application/json" });
  const url = URL.createObjectURL(data);
  const link = document.createElement("a");
  link.href = url;
  link.download = "studio-draft.json";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});

// Studio displays the sample scenes from app.js as a sheet of four archive prints.
const artwork = stage.querySelector(".art");
const sceneButtons = [...list.querySelectorAll("button")];
sceneButtons.forEach((button, index) => {
  button.classList.add("print");
  button.dataset.scene = index;
  button.style.setProperty("--delay", index * 70 + "ms");
  button.title = scenes[index].title;
});

function displayScene() {
  artwork.setAttribute("aria-label", scenes[active].en);
  if (!reducedMotion.matches) {
    artwork.animate([
      {clipPath: "inset(0 100% 0 0)"},
      {clipPath: "inset(0)"}
    ], {duration: 360, easing: "cubic-bezier(.2,.75,.22,1)"});
  }
}

list.addEventListener("click", event => {
  if (!event.target.closest("button")) return;
  artwork.getAnimations().forEach(animation => {
    if (animation.animationName === "advance") animation.currentTime = 0;
  });
  displayScene();
});

list.addEventListener("keydown", event => {
  if (!["ArrowLeft", "ArrowRight"].includes(event.key)) return;
  event.preventDefault();
  const offset = event.key === "ArrowRight" ? 1 : -1;
  const index = sceneButtons.indexOf(event.target);
  const button = sceneButtons[(index + offset + scenes.length) % scenes.length];
  button.focus();
  button.click();
});

// Only advance the storyboard while its user-initiated preview is running.
artwork.addEventListener("animationiteration", event => {
  if (!playing || event.animationName !== "advance") return;
  selectScene((active + 1) % scenes.length);
  displayScene();
});
motion.addEventListener("click", () => { motion.title = motion.textContent; });
