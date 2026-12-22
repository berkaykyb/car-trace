const handoff = document.querySelector("#handoff");
const reset = document.querySelector("#reset");
const example = document.querySelector("#example");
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
  const slider = panel.querySelector("input");
  const output = panel.querySelector("output");
  const play = panel.querySelector(".play");
  let shownTime = 0;

  const frameAt = (time) => Math.floor(time * fps + 0.001);
  const boxAt = (track, time) => data.tracks[track]?.[frameAt(time)];
  function draw(time) {
    shownTime = time;
    slider.value = video.currentTime;
    output.value = clock(data.start + video.currentTime);
    const track = index === 0 ? selected : match?.track;
    const box = track == null ? undefined : boxAt(track, time);
    indicator.hidden = !box;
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
  return {video, screen, start, seek, draw, boxAt, data, get shownTime() { return shownTime; }};
}

async function initialize() {
  const response = await fetch("/tracks");
  if (!response.ok) throw Error("Track data");
  const {fps, cameras} = await response.json();
  const [left, right] = cameras.map((data, index) => cameraView(index, data, fps));
  status.textContent = "Kamera 1'de bir aracın üzerine tıkla. Gerekirse önce videoyu duraklat.";
  example.disabled = false;
  example.onclick = () => {
    sequence = false;
    left.video.pause();
    left.seek(19.933333 - left.data.start);
    status.textContent = "Sol taraftaki gümüş araca tıkla.";
  };

  function redraw() {
    left.draw(left.shownTime);
    right.draw(right.shownTime);
    reset.disabled = selected === null;
    handoff.disabled = match === null;
  }

  left.screen.addEventListener("click", async (event) => {
    const rect = left.screen.getBoundingClientRect();
    const x = (event.clientX - rect.left) / rect.width;
    const y = (event.clientY - rect.top) / rect.height;
    const time = left.shownTime;
    const inside = left.data.tracks.flatMap((_, track) => {
      const box = left.boxAt(track, time);
      if (!box) return [];
      const [a, b, c, d] = box;
      return x >= a && x <= c && y >= b && y <= d ? [[track, (c - a) * (d - b)]] : [];
    });
    if (!inside.length) {
      status.textContent = "Bu karede tıkladığın noktada kayıtlı araç kutusu yok.";
      return;
    }
    left.video.pause();
    sequence = false;
    const current = ++revision;
    selected = inside.sort((a, b) => a[1] - b[1])[0][0];
    match = null;
    redraw();
    status.textContent = "Araç seçildi. İkinci kamera eşleşmesi hesaplanıyor…";
    try {
      const response = await fetch("/match/" + selected);
      if (!response.ok) throw Error("Match");
      const result = await response.json();
      if (current !== revision) return;
      match = result;
      redraw();
      status.textContent = "En benzer aday hazır · Benzerlik " + match.similarity.toFixed(3) +
        ". Videoları oynatınca kutular araçla birlikte görünür.";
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
    right.seek(0);
    const firstFrame = Number(Object.keys(left.data.tracks[selected])[0]);
    if (!left.boxAt(selected, left.shownTime)) left.seek(firstFrame / fps);
    left.start();
  };
  left.video.addEventListener("ended", () => {
    if (sequence && match) {
      sequence = false;
      right.start();
    }
  });
}

initialize().catch(() => { status.textContent = "Video verisi yüklenemedi. Sunucuyu yeniden başlat."; });
