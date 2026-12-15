const samples = window.archiveSamples || [];
const reduced = matchMedia("(prefers-reduced-motion: reduce)");
const processPanel = document.querySelector("#process");
const progress = document.querySelector(".progress");
const gallery = document.querySelector(".gallery");
const titles = gallery.querySelector(".titles");
const percent = document.querySelector("#percent");
const stage = gallery.querySelector(".screen");
const feature = document.querySelector(".feature");
const number = value => String(value).padStart(2, "0");
let selected = -1;

// Keep links to the original design chooser working.
if (new URLSearchParams(location.search).has("design")) {
  location.replace("designs.html" + location.search + location.hash);
}

function print(sample, index, tag) {
  const frame = document.createElement(tag);
  frame.className = "print";
  const photo = new Image();
  photo.src = sample.poster;
  photo.alt = "";
  photo.draggable = false;
  const label = document.createElement("span");
  label.className = "label";
  label.textContent = String(index + 1).padStart(3, "0");
  frame.append(photo, label);
  return frame;
}

function resetPlayer(screen) {
  const video = screen.querySelector("video");
  video.pause();
  if (video.hasAttribute("src")) {
    video.removeAttribute("src");
    video.load();
  }
  video.hidden = true;
  screen.querySelector(".cover").hidden = false;
  screen.querySelector(".error").textContent = "";
}

function setPoster(screen, sample) {
  const cover = screen.querySelector(".cover");
  const video = screen.querySelector("video");
  cover.querySelector("img").src = sample.poster;
  cover.setAttribute("aria-label", "Play " + sample.title);
  video.setAttribute("aria-label", sample.title + ". " + sample.description);
  video.poster = sample.poster;
  cover.onclick = async () => {
    resetPlayer(screen === stage ? feature : stage);
    screen.querySelector(".error").textContent = "";
    video.src = sample.video;
    cover.hidden = true;
    video.hidden = false;
    video.focus({preventScroll: true});
    try {
      await video.play();
    } catch (error) {
      if (error.name === "AbortError") return;
      resetPlayer(screen);
      cover.focus({preventScroll: true});
      screen.querySelector(".error").textContent = "Playback unavailable. Select play to retry.";
    }
  };
  video.onended = () => {
    const focused = document.activeElement === video;
    resetPlayer(screen);
    if (focused) cover.focus({preventScroll: true});
  };
}

function select(index) {
  index = (index + samples.length) % samples.length;
  if (selected === index) return;
  const previous = selected;
  selected = index;
  const sample = samples[index];
  resetPlayer(stage);
  resetPlayer(feature);
  setPoster(stage, sample);
  document.querySelector("#position").textContent = number(index + 1) + " / " + number(samples.length);
  document.querySelector("#sample-title").textContent = sample.title;
  titles.querySelector(".before").textContent = samples.at(index - 1).title;
  titles.querySelector("strong").textContent = sample.title;
  titles.querySelector(".after").textContent = samples[(index + 1) % samples.length].title;
  document.querySelector("#format").textContent = sample.format;
  document.querySelectorAll(".thumbnails button").forEach((item, i) => {
    item.setAttribute("aria-pressed", i === index);
  });
  if (!reduced.matches && previous !== -1) {
    const forward = (index - previous + samples.length) % samples.length <= samples.length / 2;
    titles.animate([
      { transform: "translateX(" + (forward ? 12 : -12) + "%)", opacity: 0.2 },
      { transform: "translateX(0)", opacity: 1 }
    ], { duration: 470, easing: "cubic-bezier(.22,.7,.22,1)" });
    // Keep the previous print beneath the moving mask until the new frame fills it.
    stage.style.backgroundImage = 'url("' + samples[previous].poster + '")';
    const wipe = stage.querySelector(".cover").animate([
      { clipPath: forward ? "inset(0 100% 0 0)" : "inset(0 0 0 100%)", opacity: 0.6 },
      { clipPath: "inset(0)", opacity: 1 }
    ], { duration: 330, easing: "cubic-bezier(.22,.7,.22,1)" });
    wipe.onfinish = () => {
      if (selected === index) stage.style.removeProperty("background-image");
    };
  }
}

function setupArchive() {
  document.querySelector("#unavailable").hidden = true;
  document.querySelector(".selection").hidden = false;
  titles.hidden = false;
  const middle = Math.floor(samples.length / 2);
  samples.forEach((sample, i) => {
    const link = print(sample, i, "a");
    link.href = "#archive";
    link.setAttribute("aria-label", "View " + sample.title);
    link.style.setProperty("--delay", Math.abs(i - middle) * 75 + "ms");
    if (i === middle) link.classList.add("center");
    link.addEventListener("click", () => select(i));
    document.querySelector(".prints").append(link);

    const thumb = print(sample, i, "button");
    thumb.setAttribute("aria-label", "Select " + sample.title);
    thumb.addEventListener("click", () => select(i));
    gallery.querySelector(".thumbnails").append(thumb);
  });
  samples.slice(0, 3).forEach((sample, i) => {
    const frame = print(sample, i, "div");
    frame.classList.add("reveal");
    document.querySelector(".stack").append(frame);
  });
  const film = samples.find(sample => sample.featured);
  if (film) {
    feature.hidden = false;
    document.querySelector("#feature-title").textContent = film.title;
    setPoster(feature, film);
  }
  select(0);
  gallery.querySelectorAll(".prev, .before").forEach(button => {
    button.onclick = () => select(selected - 1);
  });
  gallery.querySelectorAll(".next, .after").forEach(button => {
    button.onclick = () => select(selected + 1);
  });
  document.querySelector("#archive").addEventListener("keydown", event => {
    // Native player controls retain arrow-key seeking and volume adjustment.
    if (event.target.tagName === "VIDEO" || feature.contains(event.target)
        || event.altKey || event.ctrlKey || event.metaKey) return;
    const targets = {ArrowLeft: selected - 1, ArrowRight: selected + 1, Home: 0, End: samples.length - 1};
    if (!Object.hasOwn(targets, event.key)) return;
    event.preventDefault();
    select(targets[event.key]);
    if (event.target.closest(".thumbnails")) gallery.querySelector('[aria-pressed="true"]').focus();
  });

  let start;
  gallery.addEventListener("touchstart", event => {
    start = event.touches.length === 1 ? event.touches[0] : null;
  }, {passive: true});
  gallery.addEventListener("touchend", event => {
    if (!start) return;
    const end = event.changedTouches[0];
    const dx = end.clientX - start.clientX;
    const dy = end.clientY - start.clientY;
    start = null;
    if (Math.abs(dx) > 42 && Math.abs(dx) > Math.abs(dy) * 1.4) {
      if (event.cancelable) event.preventDefault();
      select(selected + Math.sign(-dx));
    }
  }, {passive: false});
  window.addEventListener("pagehide", () => {
    resetPlayer(stage);
    resetPlayer(feature);
  });
}
if (samples.length) {
  setupArchive();
} else {
  // Keep the public checkout useful without shipping private video or posters.
  const boards = [
    {poster: "reef.webp", title: "A Song in the Reef", url: "designs.html#storyboard"},
    {poster: "signal-at-dusk.webp", title: "The Signal at Dusk", url: "studio.html#storyboard"}
  ];
  boards.forEach((board, index) => {
    const link = print(board, index, "a");
    link.href = board.url;
    link.setAttribute("aria-label", "View storyboard for " + board.title);
    document.querySelector(".prints").append(link);
    document.querySelector(".stack").append(print(board, index, "div"));
  });
  document.querySelector("#archive-title").textContent = "Storyboards";
  document.querySelector('nav a[href="#archive"]').textContent = "Storyboards";
}

let pending = false;
function updateScroll() {
  pending = false;
  const height = document.documentElement.scrollHeight - innerHeight;
  const top = processPanel.getBoundingClientRect().top;
  const reveal = Math.max(0, Math.min(1, (innerHeight - top) / (innerHeight * 0.62)));
  const fraction = height > 0 ? Math.max(0, Math.min(1, scrollY / height)) : 0;
  progress.style.transform = "scaleX(" + fraction + ")";
  percent.textContent = number(Math.round(fraction * 100));
  document.body.classList.toggle("at-end", fraction > .96);
  processPanel.style.setProperty("--inset", reduced.matches ? "0%" : (1 - reveal * reveal) * 41 + "%");
  if (reveal >= 0.88 || reduced.matches) processPanel.classList.add("shown");
}
function scheduleScroll() {
  if (pending) return;
  pending = true;
  requestAnimationFrame(updateScroll);
}
window.addEventListener("scroll", scheduleScroll, {passive: true});
window.addEventListener("resize", scheduleScroll);
reduced.addEventListener("change", scheduleScroll);
updateScroll();
