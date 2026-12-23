const handoff = document.querySelector("#handoff");
const reset = document.querySelector("#reset");
const example = document.querySelector("#example");
const showBoxes = document.querySelector("#show-boxes");
const status = document.querySelector("#status");
let selected = null;
let match = null;
let sequence = false;
let revision = 0;

function clock(time) {
  const tenths = Math.floor((time + 0.0001) * 10);
  const minutes = String(Math.floor(tenths / 600)).padStart(2, "0");
  const seconds = String(Math.floor(tenths / 10) % 60).padStart(2, "0");
  return minutes + ":" + seconds + "." + tenths % 10;
}

const resultCard = document.querySelector("#result");
const headline = document.querySelector("#headline");
const actions = document.querySelector("#actions");
const jump = document.querySelector("#jump");
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

function showResult(state, title, message) {
  if (state === "scanning" && resultCard.dataset.state === state) {
    for (const animation of resultCard.getAnimations({subtree: true})) animation.currentTime = 0;
  }
  resultCard.dataset.state = state;
  headline.textContent = title;
  status.textContent = message;
  actions.hidden = state !== "matched";
  reset.hidden = state === "idle";
  if (state === "matched" && matchMedia("(max-width:780px)").matches) {
    resultCard.scrollIntoView({block: "nearest"});
  }
}

function idle(message = "Kamera 1’de bir araca tıkla. Tekerlekle yakınlaştırabilir, sürükleyerek gezinebilirsin.") {
  showResult("idle", "Takip edilecek aracı seç", message);
}

function createPanel(index, data) {
  const panel = document.querySelector("#camera-panel").content.firstElementChild.cloneNode(true);
  const label = "Kamera " + (index + 1);
  panel.id = "camera-" + (index + 1);
  panel.setAttribute("aria-label", label);
  panel.querySelector("h2 span").textContent = label;
  const video = panel.querySelector("video");
  video.src = "/cameras/" + data.camera + ".mp4";
  video.setAttribute("aria-label", label + " videosu");
  panel.querySelector("input").setAttribute("aria-label", label + " zamanı");
  panel.querySelector(".duration").textContent = clock(data.duration).slice(0, -2);
  panel.querySelector(".box span").textContent = index === 0 ? "Seçilen araç" : "Modelin adayı";
  if (index === 0) {
    panel.querySelector(".screen").classList.add("selectable");
    const overlay = document.createElement("canvas");
    overlay.width = 1280;
    overlay.height = 720;
    video.after(overlay);
  }
  document.querySelector(".cameras").append(panel);
  return panel;
}

function enableZoom(panel) {
  const screen = panel.querySelector(".screen");
  const scene = panel.querySelector(".scene");
  const scale = panel.querySelector(".scale");
  let zoom = 1;
  let x = 0;
  let y = 0;
  let drag = null;
  let moved = false;
  const clamp = (v, low, high) => Math.min(high, Math.max(low, v));

  function position(left, top) {
    x = clamp(left, 1 - zoom, 0);
    y = clamp(top, 1 - zoom, 0);
    scene.style.transform = `translate(${100*x}%, ${100*y}%) scale(${zoom})`;
    scene.style.setProperty("--inverse", 1 / zoom);
  }
  function setZoom(next, u = .5, v = .5) {
    const previous = zoom;
    zoom = clamp(Math.round(next * 10) / 10, 1, 5);
    position(u - (u-x)*zoom/previous, v - (v-y)*zoom/previous);
    scale.textContent = zoom.toLocaleString("tr-TR") + "×";
    screen.classList.toggle("zoomed", zoom > 1);
    panel.querySelector(".out").disabled = zoom === 1;
    panel.querySelector(".in").disabled = zoom === 5;
  }

  screen.addEventListener("wheel", event => {
    if (event.ctrlKey || !event.deltaY || (zoom === 1 && event.deltaY > 0)) return;
    event.preventDefault();
    const rect = screen.getBoundingClientRect();
    setZoom(zoom - Math.sign(event.deltaY) * .2,
      (event.clientX - rect.left)/rect.width, (event.clientY - rect.top)/rect.height);
  }, {passive:false});
  screen.addEventListener("pointerdown", event => {
    if (!event.isPrimary || event.button !== 0) return;
    moved = false;
    if (zoom === 1) return;
    drag = {id:event.pointerId, left:x, top:y, startX:event.clientX, startY:event.clientY};
    screen.setPointerCapture(event.pointerId);
  });
  screen.addEventListener("pointermove", event => {
    if (!drag || drag.id !== event.pointerId) return;
    const dx = event.clientX - drag.startX;
    const dy = event.clientY - drag.startY;
    if (!moved && Math.hypot(dx,dy) < 4) return;
    moved = true;
    position(drag.left + dx/screen.clientWidth, drag.top + dy/screen.clientHeight);
  });
  screen.addEventListener("lostpointercapture", () => { drag = null; });
  screen.addEventListener("click", event => {
    if (moved) event.stopImmediatePropagation();
    moved = false;
  });
  panel.querySelector(".in").onclick = () => setZoom(zoom + .5);
  panel.querySelector(".out").onclick = () => setZoom(zoom - .5);
  scale.onclick = () => setZoom(1);
  setZoom(1);
  return () => setZoom(1);
}

function enableControls(panel, video) {
  const fullscreen = panel.querySelector(".fullscreen");
  fullscreen.hidden = !document.fullscreenEnabled;
  fullscreen.onclick = async () => {
    if (document.fullscreenElement) await document.exitFullscreen();
    else await panel.requestFullscreen();
  };
  document.addEventListener("fullscreenchange", () => {
    const label = document.fullscreenElement === panel ? "Tam ekrandan çık" : "Tam ekran";
    fullscreen.title = label;
    fullscreen.setAttribute("aria-label", label);
  });
  const rates = panel.querySelectorAll("[data-rate]");
  for (const button of rates) {
    button.onclick = () => {
      video.playbackRate = Number(button.dataset.rate);
      for (const rate of rates) rate.setAttribute("aria-pressed", rate === button);
    };
  }
}

function setupNavigation() {
  const map = document.querySelector("#harita");
  const cameras = document.querySelector("#kameralar");
  const route = document.querySelector("#route");
  route.querySelector(".start").dataset.label = "Kamera 1";
  route.querySelector(".end").dataset.label = "Kamera 2";
  function navigate() {
    const onMap = location.hash === "#harita";
    sequence = false;
    document.querySelectorAll("video").forEach(video => video.pause());
    cameras.hidden = resultCard.hidden = onMap;
    map.hidden = !onMap;
    if (onMap) map.append(route);
    else resultCard.prepend(route);
    for (const link of document.querySelectorAll("nav a")) {
      if (link.hash === (onMap ? "#harita" : "#kameralar")) link.setAttribute("aria-current", "page");
      else link.removeAttribute("aria-current");
    }
    window.scrollTo(0,0);
  }
  window.addEventListener("hashchange", navigate);
  navigate();
  if (!reducedMotion.matches && matchMedia("(pointer:fine)").matches) {
    const backdrop = document.querySelector(".backdrop");
    document.addEventListener("pointermove", event => {
      backdrop.style.setProperty("--x", 10 + 60*event.clientX/innerWidth + "%");
      backdrop.style.setProperty("--y", 15 + 55*event.clientY/innerHeight + "%");
    });
  }
}

function cameraView(index, data, fps) {
  const panel = createPanel(index, data);
  const resetZoom = enableZoom(panel);
  const screen = panel.querySelector(".screen");
  const video = panel.querySelector("video");
  const indicator = panel.querySelector(".box");
  const overlay = panel.querySelector("canvas");
  const context = overlay?.getContext("2d");
  const slider = panel.querySelector("input");
  const output = panel.querySelector("output");
  const play = panel.querySelector(".play");
  enableControls(panel, video);
  const outline = getComputedStyle(panel).getPropertyValue("--selected");
  let shownTime = 0;

  const frameAt = (time) => Math.floor(time * fps + 0.001);
  const boxAt = (track, time) => data.tracks[track]?.[frameAt(time)];
  const visibleVehicles = (time) => data.tracks.flatMap((track, id) => {
    const box = track[frameAt(time)];
    return box ? [[id, box]] : [];
  });
  function draw(time) {
    shownTime = time;
    slider.value = video.currentTime;
    slider.style.setProperty("--played", 100 * video.currentTime / data.duration + "%");
    output.value = clock(data.start + video.currentTime);
    const track = index === 0 ? selected : match?.track;
    const box = track == null ? undefined : boxAt(track, time);
    indicator.hidden = !box;
    if (context) {
      context.clearRect(0, 0, overlay.width, overlay.height);
      if (showBoxes.checked) {
        context.strokeStyle = outline;
        context.lineWidth = 2.4;
        for (const [id, [x, y, right, bottom]] of visibleVehicles(time)) {
          if (id !== track) context.strokeRect(
            x * overlay.width, y * overlay.height,
            (right - x) * overlay.width, (bottom - y) * overlay.height,
          );
        }
      }
    }
    if (box) {
      const [x, y, right, bottom] = box;
      Object.assign(indicator.style, {
        left: x * 100 + "%", top: y * 100 + "%",
        width: (right - x) * 100 + "%", height: (bottom - y) * 100 + "%",
      });
    }
  }

  async function start() {
    try { await video.play(); }
    catch { status.textContent = "Video başlatılamadı. Oynat düğmesini tekrar kullan."; }
  }
  function seek(time) {
    video.currentTime = Math.min(Math.max(0, time), video.duration || data.duration);
    draw(video.currentTime);
  }
  play.addEventListener("click", () => {
    sequence = false;
    if (video.paused || video.ended) start();
    else video.pause();
  });
  video.addEventListener("play", () => {
    play.querySelector("use").setAttribute("href", "#pause");
    play.setAttribute("aria-label", "Kamera " + (index + 1) + " duraklat");
  });
  for (const event of ["pause", "ended"]) {
    video.addEventListener(event, () => {
      play.querySelector("use").setAttribute("href", "#play");
      play.setAttribute("aria-label", "Kamera " + (index + 1) + " oynat");
    });
  }
  slider.max = data.duration;
  slider.step = 1 / fps;
  slider.addEventListener("input", () => { sequence = false; seek(Number(slider.value)); });
  panel.querySelector(".back").onclick = () => { sequence = false; seek(video.currentTime - 5); };
  panel.querySelector(".forward").onclick = () => { sequence = false; seek(video.currentTime + 5); };
  video.addEventListener("seeked", () => draw(video.currentTime));
  video.addEventListener("timeupdate", () => {
    if (!("requestVideoFrameCallback" in video) || video.paused) draw(video.currentTime);
  });
  video.addEventListener("error", () => { status.textContent = "Video açılamadı."; });
  if ("requestVideoFrameCallback" in video) {
    const onFrame = (_, frame) => { draw(frame.mediaTime); video.requestVideoFrameCallback(onFrame); };
    video.requestVideoFrameCallback(onFrame);
  }
  draw(0);
  return {video, screen, resetZoom, start, seek, draw, boxAt, visibleVehicles, data, get shownTime() { return shownTime; }};
}

async function initialize() {
  const response = await fetch("/tracks");
  if (!response.ok) throw Error("Track data");
  const {fps, cameras, example_time: exampleTime} = await response.json();
  const [left, right] = cameras.map((data, index) => cameraView(index, data, fps));
  idle();
  example.disabled = false;
  example.onclick = () => {
    reset.click();
    right.video.pause();
    left.video.pause();
    left.resetZoom();
    left.seek(exampleTime - left.data.start);
    idle("Kamera 1’de sol alttaki çerçeveli araca tıkla.");
  };

  function redraw() {
    left.draw(left.shownTime);
    right.draw(right.shownTime);
    reset.disabled = selected === null;
    handoff.disabled = match === null;
  }
  showBoxes.addEventListener("change", redraw);

  left.screen.addEventListener("click", async (event) => {
    const rect = left.screen.querySelector(".scene").getBoundingClientRect();
    const x = (event.clientX - rect.left) / rect.width;
    const y = (event.clientY - rect.top) / rect.height;
    const time = left.shownTime;
    const inside = left.visibleVehicles(time).flatMap(([track, [a, b, c, d]]) => {
      const dx = Math.max(a - x, x - c, 0) * rect.width;
      const dy = Math.max(b - y, y - d, 0) * rect.height;
      const distance = Math.hypot(dx, dy);
      return distance <= 9 ? [[track, distance, (c - a) * (d - b)]] : [];
    });
    if (!inside.length) {
      if (selected === null) idle("Bu noktada iz yok. İnce çerçeveli bir araca tıkla.");
      return;
    }
    left.video.pause();
    right.video.pause();
    sequence = false;
    const current = ++revision;
    selected = inside.sort((a, b) => a[1] - b[1] || a[2] - b[2])[0][0];
    match = null;
    redraw();
    if (document.fullscreenElement) document.exitFullscreen();
    showResult("scanning", "Araç aranıyor", "Kamera 2’deki araçlar karşılaştırılıyor…");
    resultCard.scrollIntoView({block: "nearest", behavior: reducedMotion.matches ? "instant" : "smooth"});
    try {
      const [response] = await Promise.all([
        fetch("/match/" + selected),
        new Promise(resolve => setTimeout(resolve, reducedMotion.matches ? 0 : 3000)),
      ]);
      if (!response.ok) throw Error("Match");
      const result = await response.json();
      if (current !== revision) return;
      match = result.track === null ? null : result;
      redraw();
      const reasons = {
        empty: "Geçiş aralığında ikinci kamerada aday yok.",
        weak: "Benzerlik düşük. Model bu araç için eşleşme öneremedi.",
        close: "İki aday çok benzer. Model tek bir araç seçemedi.",
      };
      const similarity = result.similarity === null ? "" :
        "Kosinüs benzerliği %" + (result.similarity * 100).toLocaleString("tr-TR", {maximumFractionDigits: 1});
      if (match) {
        jump.querySelector("span").textContent = clock(match.arrival);
        showResult("matched", "Kamera 2’deki aday", similarity);
      } else {
        showResult("uncertain", "Eşleşme bulunamadı", [reasons[result.reason], similarity].filter(Boolean).join(" "));
      }
    } catch {
      if (current === revision) showResult("error", "Bağlantı hatası", "Eşleştirme tamamlanamadı. Aracı tekrar seç.");
    }
  });

  reset.onclick = () => {
    revision++;
    sequence = false;
    selected = match = null;
    redraw();
    idle();
  };
  jump.onclick = () => {
    if (!match) return;
    sequence = false;
    left.video.pause();
    right.video.pause();
    right.resetZoom();
    right.seek(match.arrival - right.data.start);
    right.screen.scrollIntoView({block: "nearest"});
  };
  handoff.onclick = () => {
    if (match === null) return;
    sequence = true;
    right.video.pause();
    left.resetZoom();
    right.resetZoom();
    left.screen.scrollIntoView({block: "nearest"});
    right.seek(match.arrival - right.data.start - 2);
    const firstFrame = Number(Object.keys(left.data.tracks[selected])[0]);
    if (!left.boxAt(selected, left.shownTime)) left.seek(firstFrame / fps);
    left.start();
  };
  function checkHandoff(time) {
    if (!sequence || match === null || selected === null) return;
    const frames = Object.keys(left.data.tracks[selected]);
    const exitFrame = Number(frames.at(-1)) + 1;
    if (Math.floor(time * fps + 0.001) < exitFrame && !left.video.ended) return;
    sequence = false;
    left.video.pause();
    left.seek(exitFrame / fps);
    right.screen.scrollIntoView({block: "nearest"});
    right.start();
  }
  if ("requestVideoFrameCallback" in left.video) {
    const onFrame = (_, frame) => {
      checkHandoff(frame.mediaTime);
      left.video.requestVideoFrameCallback(onFrame);
    };
    left.video.requestVideoFrameCallback(onFrame);
  } else {
    left.video.addEventListener("timeupdate", () => checkHandoff(left.video.currentTime));
  }
  left.video.addEventListener("ended", () => checkHandoff(left.video.currentTime));
}

setupNavigation();
initialize().catch(() => { status.textContent = "Video verisi yüklenemedi. Sunucuyu yeniden başlat."; });
