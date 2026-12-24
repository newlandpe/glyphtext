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
  for (const name of JSON.parse(bridge.styles())) {
    const option = new Option(name, name);
    // A style without a translation keeps its file name.
    if (t(`style_${name}`) !== `style_${name}`) show(option, `style_${name}`);
    $("style").add(option);
  }
  $("style").value = "label";
  for (const name of JSON.parse(bridge.icons())) {
    // Names come from icons.txt, so own icons need no translation.
    $("icon").add(new Option(name, name));
  }
  for (const [name, hex] of JSON.parse(bridge.colors())) {
    const button = document.createElement("button");
    button.style.background = hex;
    button.dataset.hex = hex;
    button.dataset.i18nTitle = `color_${name}`;
    button.dataset.i18nAriaLabel = `color_${name}`;
    button.title = t(`color_${name}`);
    button.setAttribute("aria-label", button.title);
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
  const shaped = bridge.has_shape($("style").value);
  $("edgeRow").hidden = !shaped;
  $("iconRow").hidden = !shaped;
  $("shadowRow").hidden = !shaped;
  label?.destroy();
  label = null;
  try {
    label = bridge.make_label($("text").value, $("style").value, $("color").value,
      $("useGradient").checked ? $("gradient").value : undefined,
      shaped && $("useEdge").checked ? `${$("edgeLeft").value},${$("edgeRight").value}` : "",
      Math.min(8, Math.max(0, Math.round(+$("spacing").value) || 0)),
      $("shadow").checked, $("font").value, $("icon").value,
      $("shadowSide").value);
    URL.revokeObjectURL($("preview").src);
    $("preview").src = URL.createObjectURL(new Blob([pngBytes(1)], { type: "image/png" }));
    $("preview").style.width = `${label.width * 6}px`;
    show($("status"), "size", { width: label.width, height: label.height });
  } catch (error) {
    showRaw($("status"), message(error));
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

for (const [code, { name }] of Object.entries(LANGUAGES)) {
  $("language").add(new Option(name, code));
}
$("language").value = language;
$("language").onchange = () => {
  setLanguage($("language").value);
  update();
};

document.querySelector("main").addEventListener("input", (event) => {
  if (event.target.id === "cell") mark();
  else if (!["sheet", "language"].includes(event.target.id)) update();
});

$("download").onclick = () => save(pngBytes(scaleValue()), "label.png");

$("sheet").onchange = async () => {
  const file = $("sheet").files[0];
  if (!file) return;
  sheetName = file.name;
  showSheet(new Uint8Array(await file.arrayBuffer()));
  $("result").hidden = true;
  showRaw($("sheetStatus"), "");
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
    show($("sheetStatus"), "cellError");
    return;
  }
  try {
    const data = py.toPy(sheetData);
    const proxy = bridge.insert(label, data, sheetName, $("cell").value,
      $("force").checked, $("style").value);
    const [bytes, chars] = proxy.toJs();
    proxy.destroy();
    data.destroy();
    showSheet(bytes);
    save(bytes, sheetName);
    const codes = [...chars].map((c) => "U+" + c.codePointAt(0).toString(16).toUpperCase());
    $("chars").textContent = codes.join(" ");
    $("chars").dataset.chars = chars;
    $("result").hidden = false;
    show($("sheetStatus"), "updated");
  } catch (error) {
    showRaw($("sheetStatus"), message(error));
  }
};

$("copy").onclick = () => navigator.clipboard.writeText($("chars").dataset.chars).then(
  () => { show($("sheetStatus"), "copied"); },
  () => { show($("sheetStatus"), "copyBlocked"); });

init().catch((error) => { show($("status"), "loadFailed", { error: error.message }); });
