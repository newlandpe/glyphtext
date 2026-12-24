// Interface translations. Each language needs its own name and the same keys.
const LANGUAGES = {
  en: {
    name: "English",
    strings: {
      labelText: "Label text",
      customColor: "Custom color",
      secondColor: "Second color",
      style: "Style",
      style_label: "Label",
      style_pill: "Pill",
      style_badge: "Badge",
      ownEdge: "Own edge color",
      edgeLeft: "Edge, left",
      edgeRight: "Edge, right",
      fontAuto: "From style",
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
      fontCompact: "Compact",
      fontWide: "Wide",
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
      color_player: "player",
      color_pro: "pro",
      color_platinum: "platinum",
      color_ruby: "ruby",
      color_elite: "elite",
      color_ultimate: "ultimate",
      color_helper: "helper",
      color_trial: "trial",
      color_mod: "mod",
      color_admin: "admin",
      color_owner: "owner",
    },
  },
  uk: {
    name: "Українська",
    strings: {
      labelText: "Текст напису",
      customColor: "Свій колір",
      secondColor: "Другий колір",
      style: "Стиль",
      style_label: "Напис",
      style_pill: "Пігулка",
      style_badge: "Значок",
      ownEdge: "Свій колір кромки",
      edgeLeft: "Кромка зліва",
      edgeRight: "Кромка справа",
      fontAuto: "Зі стилю",
      font: "Шрифт",
      spacing: "Відступ",
      scale: "Масштаб",
      cell: "Клітинка",
      sheet: "Аркуш, наприклад glyph_E0.png",
      gradient: "Градієнт",
      shadow: "Тінь",
      force: "Перезаписати зайняті",
      fontDefault: "Звичайний",
      fontRunes: "Руни",
      fontCompact: "Компактний",
      fontWide: "Широкий",
      download: "Завантажити PNG",
      insertTitle: "Вставити в аркуш гліфів",
      insert: "Вставити й завантажити",
      copy: "Копіювати символи",
      loading: "Завантаження Python…",
      color: "Колір",
      preview: "Попередній перегляд напису",
      sheetView: "Аркуш гліфів: натисніть на клітинку",
      language: "Мова",
      sample: "Крамниця",
      size: "Розмір: {width}×{height} px",
      cellError: "Клітинка: дві шістнадцяткові цифри, наприклад A3",
      updated: "Аркуш оновлено",
      copied: "Символи скопійовано",
      copyBlocked: "Браузер не дозволив копіювання",
      loadFailed: "Не вдалося завантажити: {error}. Оновіть сторінку.",
      color_red: "червоний",
      color_orange: "помаранчевий",
      color_yellow: "жовтий",
      color_lime: "салатовий",
      color_green: "зелений",
      color_aqua: "аквамариновий",
      color_cyan: "блакитний",
      color_blue: "синій",
      color_purple: "фіолетовий",
      color_pink: "рожевий",
      color_gray: "сірий",
      color_white: "білий",
      color_player: "гравець",
      color_pro: "про",
      color_platinum: "платина",
      color_ruby: "рубін",
      color_elite: "еліта",
      color_ultimate: "ультимат",
      color_helper: "помічник",
      color_trial: "стажер",
      color_mod: "модератор",
      color_admin: "адмін",
      color_owner: "власник",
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
