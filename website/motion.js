// A single readable heading, with decorative slices behind its face in 3D space.
const wordmark = document.querySelector("#wordmark");
const face = wordmark.querySelector(".face");
for (let layer = 1; layer <= 16; layer++) {
  const slice = face.cloneNode(true);
  slice.setAttribute("aria-hidden", "true");
  slice.className = "depth";
  slice.style.transform = "translateZ(" + (-layer * 0.012) + "em)";
  slice.style.color = "hsl(12 66% " + (30 + layer * 1.1) + "%)";
  wordmark.append(slice);
}

const pointerMotion = matchMedia(
  "(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference) and (forced-colors: none)"
);
const dot = document.querySelector(".pointer");
const ring = document.querySelector(".ring");
const prints = document.querySelector(".prints");
let magnet = null;
let x = 0;
let y = 0;
let ringX = 0;
let ringY = 0;
let frame = 0;
let lastTime = 0;

function releaseButton() {
  if (!magnet) return;
  magnet.style.removeProperty("transform");
  magnet = null;
}

function clearPointer() {
  document.body.classList.remove("tracking");
  cancelAnimationFrame(frame);
  frame = 0;
  releaseButton();
  wordmark.style.removeProperty("transform");
  prints.style.removeProperty("transform");
}

function drawPointer(time) {
  // Ease the ring independently of the precise hit point, even on high-refresh screens.
  const follow = 1 - Math.exp(-Math.max(1, time - lastTime) / 72);
  lastTime = time;
  ringX += (x - ringX) * follow;
  ringY += (y - ringY) * follow;
  ring.style.transform = "translate3d(" + ringX + "px," + ringY + "px,0)";
  frame = Math.hypot(ringX - x, ringY - y) > .2 ? requestAnimationFrame(drawPointer) : 0;
}

function movePointer(event) {
  if (!pointerMotion.matches || event.pointerType !== "mouse" || event.target.closest("video")) {
    clearPointer();
    return;
  }
  x = event.clientX;
  y = event.clientY;
  if (!document.body.classList.contains("tracking")) {
    ringX = x;
    ringY = y;
    document.body.classList.add("tracking");
  }
  dot.style.transform = "translate3d(" + x + "px," + y + "px,0)";
  if (!frame) {
    lastTime = performance.now() - 16;
    frame = requestAnimationFrame(drawPointer);
  }

  if (scrollY < innerHeight) {
    const u = 2 * x / innerWidth - 1;
    const v = 2 * y / innerHeight - 1;
    wordmark.style.transform = "rotateX(" + (8 + v * 11) + "deg) rotateY(" + (-u * 11) + "deg)";
    prints.style.transform = "translate3d(" + u * 24 + "px," + v * 10 + "px,0) rotateY(" + (-u * 9) + "deg)";
  }

  const target = event.target.closest("a.button, button.round");
  if (target !== magnet) releaseButton();
  if (target) {
    magnet = target;
    const box = target.getBoundingClientRect();
    const dx = (x - box.left - box.width / 2) * .22;
    const dy = (y - box.top - box.height / 2) * .32;
    target.style.transform = "translate(" + dx + "px," + dy + "px)";
  }
}

document.addEventListener("pointermove", movePointer, {passive: true});
document.documentElement.addEventListener("pointerleave", clearPointer);
document.addEventListener("keydown", clearPointer);
window.addEventListener("blur", clearPointer);
window.addEventListener("scroll", releaseButton, {passive: true});
pointerMotion.addEventListener("change", clearPointer);
