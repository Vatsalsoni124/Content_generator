const draftForm = document.querySelector("#draft-form");
const statusText = document.querySelector("#draft-status");
let savedDraft;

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
  draftForm.elements.title.value = "A Song in the Reef";
  draftForm.elements.idea.value = "A little fish follows a song through the reef and helps a young whale find its mother.";
  draftForm.elements.language.value = "en-hi";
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
