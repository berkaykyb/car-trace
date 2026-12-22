const find = (selector) => element.querySelector(selector);
const root = find(".trace");
const view = find("#trace-view");
const query = find("#trace-query");
const example = find("#trace-example");
const random = find("#trace-random");
const queryPhoto = find("#trace-query-photo");
const methodOptions = Array.from(root.querySelectorAll(".trace-methods input"));
const reveal = find("#trace-reveal");
const reference = find("#trace-reference");
const status = find("#trace-status");
const results = find("#trace-results");
const zoom = find("#trace-zoom");
const options = Array.from(query.options);
let revision = 0;

function updateVisibility() {
  const shown = methodOptions.find((option) => option.checked).value;
  for (const panel of results.querySelectorAll("[data-method]")) {
    panel.hidden = !shown.includes(panel.dataset.method);
  }
  const revealed = reveal.getAttribute("aria-pressed") === "true";
  root.dataset.reveal = String(revealed);
  reference.hidden = !revealed;
  reveal.textContent = revealed ? "Doğru eşleşmeyi gizle" : "Doğru eşleşmeyi göster";
}

async function refresh() {
  const request = ++revision;
  queryPhoto.replaceChildren();
  results.replaceChildren();
  reference.replaceChildren();
  reveal.setAttribute("aria-pressed", "false");
  updateVisibility();
  reveal.disabled = true;
  if (query.value === "") {
    results.setAttribute("aria-busy", "false");
    status.textContent = "Bu görüntü kodunda sorgu bulunamadı.";
    return;
  }
  results.setAttribute("aria-busy", "true");
  status.textContent = "Adaylar aranıyor…";
  try {
    const payload = await server.lookup(Number(query.value));
    if (request !== revision) return;
    if (payload.error) {
      status.textContent = payload.error;
      return;
    }
    queryPhoto.innerHTML = payload.query;
    results.innerHTML = payload.panels;
    reference.innerHTML = payload.reference;
    reveal.disabled = false;
    updateVisibility();
    status.textContent = "";
  } catch {
    if (request === revision) status.textContent = "Arama tamamlanamadı. Sorguyu yeniden seç.";
  } finally {
    if (request === revision) results.setAttribute("aria-busy", "false");
  }
}

function filter() {
  const selected = query.value;
  query.replaceChildren(...options.filter((option) => !view.value || option.dataset.view === view.value));
  if (Array.from(query.options).some((option) => option.value === selected)) query.value = selected;
  random.disabled = query.options.length === 0;
}

view.addEventListener("change", () => {
  example.value = "";
  filter();
  refresh();
});
query.addEventListener("change", () => {
  example.value = "";
  refresh();
});
find("#trace-examples").hidden = example.options.length === 1;
example.addEventListener("change", () => {
  if (!example.value) return;
  view.value = "";
  filter();
  query.value = example.value;
  refresh();
});
random.addEventListener("click", () => {
  const choices = Array.from(query.options).filter((option) => option.value !== query.value);
  if (choices.length) query.value = choices[Math.floor(Math.random() * choices.length)].value;
  example.value = "";
  refresh();
});
for (const option of methodOptions) option.addEventListener("change", updateVisibility);
reveal.addEventListener("click", () => {
  const visible = reveal.getAttribute("aria-pressed") === "true";
  reveal.setAttribute("aria-pressed", String(!visible));
  updateVisibility();
});
root.addEventListener("click", (event) => {
  const photo = event.target.closest(".trace-photo");
  if (!photo) return;
  const image = photo.querySelector("img");
  const large = zoom.querySelector("img");
  large.src = image.src;
  large.alt = image.alt;
  zoom.showModal();
});
refresh();
