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

function cameraView(index, data, fps) {
  const panel = document.querySelector("#camera-" + (index + 1));
  const screen = panel.querySelector(".screen");
  const video = panel.querySelector("video");
  const indicator = panel.querySelector(".box");
  const overlay = panel.querySelector("canvas");
  const context = overlay?.getContext("2d");
  const slider = panel.querySelector("input");
  const output = panel.querySelector("output");
  const play = panel.querySelector(".play");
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
    output.value = clock(data.start + video.currentTime);
    const track = index === 0 ? selected : match?.track;
    const box = track == null ? undefined : boxAt(track, time);
    indicator.hidden = !box;
    if (context) {
      context.clearRect(0, 0, overlay.width, overlay.height);
      if (showBoxes.checked) {
        context.strokeStyle = "rgba(133, 255, 205, .85)";
        context.lineWidth = 1.5;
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
    play.textContent = "Duraklat";
    play.setAttribute("aria-label", "Kamera " + (index + 1) + " duraklat");
  });
  for (const event of ["pause", "ended"]) {
    video.addEventListener(event, () => {
      play.textContent = "Oynat";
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
  return {video, screen, start, seek, draw, boxAt, visibleVehicles, data, get shownTime() { return shownTime; }};
}

async function initialize() {
  const response = await fetch("/tracks");
  if (!response.ok) throw Error("Track data");
  const {fps, cameras, example_time: exampleTime} = await response.json();
  const [left, right] = cameras.map((data, index) => cameraView(index, data, fps));
  status.textContent = "Kamera 1'de bir aracın üzerine tıkla. Gerekirse önce videoyu duraklat.";
  example.disabled = false;
  example.onclick = () => {
    reset.click();
    right.video.pause();
    left.video.pause();
    left.seek(exampleTime - left.data.start);
    status.textContent = "Sol alttaki çerçeveli araca tıkla.";
  };

  function redraw() {
    left.draw(left.shownTime);
    right.draw(right.shownTime);
    reset.disabled = selected === null;
    handoff.disabled = match === null;
  }
  showBoxes.addEventListener("change", redraw);

  left.screen.addEventListener("click", async (event) => {
    const rect = left.screen.getBoundingClientRect();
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
      status.textContent = "Bu noktada iz yok. İnce çerçeveli bir araca tıkla.";
      return;
    }
    left.video.pause();
    right.video.pause();
    sequence = false;
    const current = ++revision;
    selected = inside.sort((a, b) => a[1] - b[1] || a[2] - b[2])[0][0];
    match = null;
    redraw();
    status.textContent = "Araç seçildi. İkinci kamera eşleşmesi hesaplanıyor…";
    try {
      const response = await fetch("/match/" + selected);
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
      status.textContent = match
        ? "Kamera 2 · " + clock(match.arrival) + " · Kosinüs benzerliği " +
          match.similarity.toFixed(3).replace(".", ",")
        : reasons[result.reason];
    } catch {
      if (current === revision) status.textContent = "Eşleştirme tamamlanamadı. Aracı tekrar seç.";
    }
  });

  reset.onclick = () => {
    revision++;
    sequence = false;
    selected = match = null;
    redraw();
    status.textContent = "Kamera 1'de bir araca tıkla.";
  };
  handoff.onclick = () => {
    if (match === null) return;
    sequence = true;
    right.video.pause();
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

initialize().catch(() => { status.textContent = "Video verisi yüklenemedi. Sunucuyu yeniden başlat."; });
