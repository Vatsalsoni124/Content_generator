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
  const reef = document.querySelector("#storyboard .reef");
  draftForm.elements.title.value = reef ? "A Song in the Reef" : "The Signal at Dusk";
  draftForm.elements.idea.value = reef
    ? "A little fish follows a song through the reef and helps a lost whale find its way home."
    : "A traveller follows three notes echoing through a canyon, finds a radio telescope and sings a duet with a distant observatory.";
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
