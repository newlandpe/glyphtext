// Interface translations. Each language needs its own name and the same keys.
const LANGUAGES = {
  en: {
    name: "English",
    strings: {
      labelText: "Label text",
      customColor: "Custom color",
      bottomColor: "Bottom color",
      font: "Font",
      spacing: "Spacing",
      scale: "Scale",
      cell: "Cell",
      sheet: "Sheet, e.g. glyph_E0.png",
      gradient: "Gradient",
      shadow: "Shadow",
      force: "Overwrite used cells",
      fontDefault: "Default",
      fontRunes: "Runes",
      download: "Download PNG",
      insertTitle: "Insert into a glyph sheet",
      insert: "Insert and download",
      copy: "Copy characters",
      loading: "Loading Python…",
      color: "Color",
      preview: "Label preview",
      sheetView: "Glyph sheet: click a cell",
      language: "Language",
      sample: "Shop",
      size: "Size: {width}×{height} px",
      cellError: "Cell: two hex digits, e.g. A3",
      updated: "Sheet updated",
      copied: "Characters copied",
      copyBlocked: "The browser blocked copying",
      loadFailed: "Failed to load: {error}. Reload the page.",
      color_red: "red",
      color_orange: "orange",
      color_yellow: "yellow",
      color_lime: "lime",
      color_green: "green",
      color_aqua: "aqua",
      color_cyan: "cyan",
      color_blue: "blue",
      color_purple: "purple",
      color_pink: "pink",
      color_gray: "gray",
      color_white: "white",
    },
  },
};

let language = "en";

function t(key, values = {}) {
  const text = LANGUAGES[language].strings[key] ?? LANGUAGES.en.strings[key] ?? key;
  return text.replace(/\{(\w+)\}/g, (match, name) => values[name] ?? match);
}

// Shows a translated message that follows later language changes.
function show(element, key, values = {}) {
  element.dataset.i18n = key;
  element.dataset.values = JSON.stringify(values);
  element.textContent = t(key, values);
}

// Shows text that has no translation, such as a Python error.
function showRaw(element, text) {
  delete element.dataset.i18n;
  element.textContent = text;
}

function setLanguage(code) {
  language = Object.hasOwn(LANGUAGES, code) ? code : "en";
  document.documentElement.lang = language;
  for (const el of document.querySelectorAll("[data-i18n]")) {
    el.textContent = t(el.dataset.i18n, JSON.parse(el.dataset.values || "{}"));
  }
  for (const attribute of ["alt", "aria-label", "title"]) {
    for (const el of document.querySelectorAll(`[data-i18n-${attribute}]`)) {
      el.setAttribute(attribute, t(el.getAttribute(`data-i18n-${attribute}`)));
    }
  }
  // The sample text is replaced only if the user has not typed their own.
  for (const el of document.querySelectorAll("[data-i18n-value]")) {
    const key = el.dataset.i18nValue;
    if (Object.values(LANGUAGES).some((l) => l.strings[key] === el.value)) el.value = t(key);
  }
  try { localStorage.setItem("language", language); } catch {}
}

function preferredLanguage() {
  try {
    const saved = localStorage.getItem("language");
    if (saved) return saved;
  } catch {}
  return navigator.language.split("-")[0];
}

setLanguage(preferredLanguage());
