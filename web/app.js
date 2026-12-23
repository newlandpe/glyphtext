const $ = (id) => document.getElementById(id);
let bridge, py, label, sheetData, sheetName;

async function init() {
  py = await loadPyodide();
  await py.loadPackage("Pillow");
  const names = await (await fetch("manifest.json")).json();
  for (const name of names) {
    const response = await fetch(name);
    if (!response.ok) throw new Error(`${name}: HTTP ${response.status}`);
    const dir = name.includes("/") ? name.split("/")[0] : "";
    if (dir) py.FS.mkdirTree(dir);
    py.FS.writeFile(name, await response.text());
  }
  py.runPython("import sys; sys.path.insert(0, '.')");
  bridge = py.pyimport("bridge");
  const colors = py.pyimport("glyphlib.palette").COLORS.toJs();
  for (const [name, hex] of colors) {
    const button = document.createElement("button");
    button.style.background = hex;
    button.dataset.hex = hex;
    button.title = name;
    button.setAttribute("aria-label", name);
    button.onclick = () => { $("color").value = hex; update(); };
    $("swatches").append(button);
  }
  update();
}

// The last line of a Python traceback holds the message.
const message = (error) => error.message.trim().split("\n").pop().replace(/^\w+Error: /, "");

function save(bytes, name) {
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([bytes], { type: "image/png" }));
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
}

function pngBytes(scale) {
  const proxy = bridge.png(label, scale);
  const bytes = proxy.toJs();
  proxy.destroy();
  return bytes;
}

const scaleValue = () => Math.min(32, Math.max(1, Math.round(+$("scale").value) || 1));

function update() {
  if (!bridge) return;
  $("color").style.color = $("color").value;
  for (const button of $("swatches").children) {
    button.setAttribute("aria-pressed", button.dataset.hex === $("color").value);
  }
  label?.destroy();
  label = null;
  try {
    label = bridge.make_label($("text").value, $("color").value,
      $("useGradient").checked ? $("gradient").value : undefined,
      Math.min(8, Math.max(0, Math.round(+$("spacing").value) || 0)),
      $("shadow").checked, $("font").value);
    URL.revokeObjectURL($("preview").src);
    $("preview").src = URL.createObjectURL(new Blob([pngBytes(1)], { type: "image/png" }));
    $("preview").style.width = `${label.width * 6}px`;
    $("status").textContent = `Розмір: ${label.width}×${label.height} px`;
  } catch (error) {
    $("status").textContent = message(error);
  }
  $("preview").hidden = !label;
  $("download").disabled = !label;
  $("insert").disabled = !label || !sheetData;
}

function showSheet(bytes) {
  sheetData = bytes;
  URL.revokeObjectURL($("sheetView").src);
  $("sheetView").src = URL.createObjectURL(new Blob([bytes], { type: "image/png" }));
  $("picker").hidden = false;
}

function mark() {
  const cell = $("cell").value;
  const valid = /^[0-9a-f]{2}$/i.test(cell);
  $("marker").hidden = !valid;
  if (!valid) return;
  $("marker").style.top = `${parseInt(cell[0], 16) * 6.25}%`;
  $("marker").style.left = `${parseInt(cell[1], 16) * 6.25}%`;
}

document.querySelector("main").addEventListener("input", (event) => {
  if (event.target.id === "cell") mark();
  else if (event.target.id !== "sheet") update();
});

$("download").onclick = () => save(pngBytes(scaleValue()), "label.png");

$("sheet").onchange = async () => {
  const file = $("sheet").files[0];
  if (!file) return;
  sheetName = file.name;
  showSheet(new Uint8Array(await file.arrayBuffer()));
  $("result").hidden = true;
  $("sheetStatus").textContent = "";
  mark();
  update();
};

$("sheetView").onclick = (event) => {
  const box = event.target.getBoundingClientRect();
  const index = (offset, size) => Math.min(15, Math.floor(offset / size * 16)).toString(16);
  $("cell").value = (index(event.clientY - box.top, box.height)
    + index(event.clientX - box.left, box.width)).toUpperCase();
  mark();
};

$("insert").onclick = () => {
  $("result").hidden = true;
  if (!/^[0-9a-f]{2}$/i.test($("cell").value)) {
    $("sheetStatus").textContent = "Клітинка: дві шістнадцяткові цифри, наприклад A3";
    return;
  }
  try {
    const data = py.toPy(sheetData);
    const proxy = bridge.insert(label, data, sheetName, $("cell").value, $("force").checked);
    const [bytes, chars] = proxy.toJs();
    proxy.destroy();
    data.destroy();
    showSheet(bytes);
    save(bytes, sheetName);
    const codes = [...chars].map((c) => "U+" + c.codePointAt(0).toString(16).toUpperCase());
    $("chars").textContent = codes.join(" ");
    $("chars").dataset.chars = chars;
    $("result").hidden = false;
    $("sheetStatus").textContent = "Аркуш оновлено";
  } catch (error) {
    $("sheetStatus").textContent = message(error);
  }
};

$("copy").onclick = () => navigator.clipboard.writeText($("chars").dataset.chars).then(
  () => { $("sheetStatus").textContent = "Символи скопійовано"; },
  () => { $("sheetStatus").textContent = "Браузер не дозволив копіювання"; });

init().catch((error) => { $("status").textContent = `Не вдалося завантажити: ${error.message}. Оновіть сторінку.`; });
