"use strict";

const byId = (id) => document.getElementById(id);
const filters = byId("filters");
const form = byId("filter-form");
const details = byId("details");
const catalog = byId("catalog");
const narrow = matchMedia("(max-width: 800px)");
const money = new Intl.NumberFormat("ru-RU");
const plurals = new Intl.PluralRules("ru-RU");
const day = new Intl.DateTimeFormat("ru-RU", { day: "numeric", month: "short", timeZone: "UTC" });
const eventWords = { one: "событие", few: "события", many: "событий" };
const reviewWords = { one: "отзыв", few: "отзыва", many: "отзывов" };

function read(key, fallback) {
  try {
    return JSON.parse(localStorage.getItem(`cityevents-demo:${key}`)) ?? fallback;
  } catch {
    return fallback;
  }
}

function store(key, value) {
  try {
    localStorage.setItem(`cityevents-demo:${key}`, JSON.stringify(value));
  } catch {
    // The catalog stays usable when a browser blocks local storage.
  }
}

function readIds(key) {
  const result = read(key, []);
  return new Set(Array.isArray(result) ? result.filter(Number.isInteger) : []);
}

const favorites = readIds("favorites");
const bookings = readIds("bookings");
let data;
let fetchFailed = false;
let savedMode = false;
let activeCategory = null;
let activeEvent = null;
let toastTimer;

const escape = (value) => String(value ?? "").replace(/[&<>"']/g, (character) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
})[character]);
const count = (amount, words) => `${amount} ${words[plurals.select(amount)] ?? words.many}`;
const displayDate = (date) => day.format(new Date(`${date}T12:00:00Z`));
const check = (event) => event.average_check ?? event.price_from;
const rubles = (value) => `${money.format(value)} ₽`;
const price = (event) => check(event) ? rubles(check(event)) : "Бесплатно";
const summaryDates = (event) => event.date_start === event.date_end
  ? displayDate(event.date_start)
  : `${displayDate(event.date_start)} — ${displayDate(event.date_end)}`;
const categoryName = (event) => data.categories.find(({ id }) => id === event.category_id)?.name ?? "Событие";
const reviewCount = (event) => data.reviews.filter(({ event_id }) => event_id === event.id).length;
const score = (rating) => String(rating).replace(".", ",");

function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  const button = byId("theme-toggle");
  button.textContent = theme === "dark" ? "☀" : "☾";
  button.setAttribute("aria-label", theme === "dark" ? "Включить светлую тему" : "Включить тёмную тему");
  store("theme", theme);
}

function setDrawer(open, restoreFocus = true) {
  const visible = Boolean(open && narrow.matches);
  filters.dataset.open = String(visible);
  byId("drawer-scrim").hidden = !visible;
  byId("filter-toggle").setAttribute("aria-expanded", String(visible));
  document.body.classList.toggle("drawer-open", visible);
  if (visible) byId("close-filters").focus();
  else if (restoreFocus && narrow.matches) byId("filter-toggle").focus();
}

function setSavedMode(enabled) {
  savedMode = enabled;
  byId("saved-toggle").setAttribute("aria-pressed", String(enabled));
  byId("saved-toggle").setAttribute("aria-label", enabled ? "Вернуться к афише" : "Показать избранное");
  byId("page-title").textContent = enabled ? "Избранное" : "Афиша";
  byId("categories").hidden = enabled;
  byId("filter-toggle").hidden = enabled;
  filters.hidden = enabled;
  document.querySelector(".layout").classList.toggle("saved-layout", enabled);
  setDrawer(false, false);
  render();
}

function selectedEvents() {
  if (savedMode) return data.events.filter(({ id }) => favorites.has(id));
  const city = Number(byId("city").value);
  const query = byId("query").value.trim().toLocaleLowerCase("ru");
  const budget = Number(byId("budget").value);
  const orders = {
    rating: (a, b) => b.rating - a.rating,
    price: (a, b) => check(a) - check(b),
    date: (a, b) => a.date_start.localeCompare(b.date_start),
  };
  return data.events.filter((event) => (
    event.city_id === city
    && (activeCategory === null || event.category_id === activeCategory)
    && check(event) <= budget
    && (!query || [event.title, event.address, event.description].some(
      (field) => field.toLocaleLowerCase("ru").includes(query),
    ))
  )).sort(orders[byId("sort").value]);
}

function updateBudget() {
  const limit = Number(byId("budget").value);
  byId("budget-value").value = limit ? `до ${rubles(limit)}` : "Бесплатно";
}

function card(event) {
  const saved = favorites.has(event.id);
  return `
    <article class="card">
      <div class="card-media">
        <img src="${escape(event.image_small)}" srcset="${escape(event.image_small)} 480w, ${escape(event.image_url)} 960w"
             sizes="(max-width: 470px) 94vw, (max-width: 560px) 440px, (max-width: 800px) 48vw, 480px"
             alt="${escape(event.photo_caption)}" width="960" height="600" loading="lazy" decoding="async">
        <span class="card-category">${escape(categoryName(event))}</span>
        <button class="favorite" type="button" data-favorite="${event.id}" aria-pressed="${saved}" aria-label="${saved ? "Убрать из избранного" : "В избранное"}: ${escape(event.title)}">${saved ? "♥" : "♡"}</button>
      </div>
      <div class="card-caption">
        <h2>${escape(event.title)}</h2>
        <p class="place">${escape(event.address)}</p>
      </div>
      <div class="card-body">
        <p class="description">${escape(event.description)}</p>
        <ul class="facts">
          <li><strong>★ ${escape(score(event.rating))}</strong> · ${count(reviewCount(event), reviewWords)}</li>
          <li>${escape(price(event))}</li>
          <li>${escape(summaryDates(event))}</li>
          <li>${escape(event.working_hours)}</li>
        </ul>
        <button class="quiet-button" type="button" data-details="${event.id}">Подробнее</button>
      </div>
    </article>`;
}

function empty(title, body, action, attribute) {
  catalog.innerHTML = `<div class="empty"><h2>${title}</h2><p>${body}</p><button class="primary-button" type="button" ${attribute}>${action}</button></div>`;
}

function render() {
  byId("saved-count").hidden = favorites.size === 0;
  byId("saved-count").textContent = favorites.size;
  if (!data) {
    if (fetchFailed) {
      catalog.setAttribute("aria-busy", "false");
      byId("context-count").textContent = "Ошибка загрузки";
      empty("Афиша не загрузилась", "Обновите каталог и попробуйте ещё раз.", "Повторить", "data-retry");
    }
    return;
  }
  const results = selectedEvents();
  byId("context-city").textContent = savedMode
    ? "Сохранённые"
    : data.cities.find(({ id }) => id === Number(byId("city").value))?.name ?? "Все города";
  byId("context-count").textContent = count(results.length, eventWords);
  catalog.setAttribute("aria-busy", "false");
  if (results.length) catalog.innerHTML = results.map(card).join("");
  else if (savedMode) empty("Избранное пусто", "Отметьте событие сердцем, чтобы сохранить его здесь.", "Вернуться к афише", "data-home");
  else empty("События не найдены", "Измените запрос, категорию или бюджет.", "Сбросить фильтры", "data-reset");
}

function updateCategories() {
  byId("categories").innerHTML = [{ id: "", name: "Все" }, ...data.categories].map(({ id, name }) => (
    `<button class="chip" type="button" data-category="${id}" aria-pressed="${id === (activeCategory ?? "")}">${escape(name)}</button>`
  )).join("");
}

function reset() {
  form.reset();
  activeCategory = null;
  updateBudget();
  if (data) updateCategories();
  render();
}

function showDetails(event) {
  activeEvent = event;
  const reviews = data.reviews.filter(({ event_id }) => event_id === event.id);
  byId("sheet-content").innerHTML = `
    <img class="sheet-photo" src="${escape(event.image_url)}" alt="${escape(event.photo_caption)}" width="960" height="600">
    <article class="sheet-description">
      <h2 id="event-title">${escape(event.title)}</h2>
      <p class="place">${escape(event.address)}</p>
      <p>${escape(event.description)}</p>
      <dl class="sheet-plan">
        <div><dt>Даты</dt><dd>${escape(summaryDates(event))}</dd></div>
        <div><dt>Часы работы</dt><dd>${escape(event.working_hours)}</dd></div>
        <div><dt>Средний чек</dt><dd>${escape(price(event))}</dd></div>
      </dl>
      ${event.visitor_note ? `<h3>Перед визитом</h3><p>${escape(event.visitor_note)}</p>` : ""}
      ${reviews.length ? `<h3>Отзывы</h3>${reviews.map((review) => `<div class="review"><b>${escape(review.author)} · ★ ${escape(score(review.rating))}</b><p>${escape(review.text)}</p></div>`).join("")}` : ""}
    </article>`;
  byId("sheet-price").textContent = event.price_from ? `от ${rubles(event.price_from)}` : "Бесплатно";
  const booking = byId("demo-book");
  booking.disabled = bookings.has(event.id);
  booking.textContent = booking.disabled ? "Демо-бронь сохранена" : "Демо-бронирование";
  details.showModal();
  byId("sheet-content").scrollTop = 0;
}

function toast(message) {
  const element = byId("toast");
  clearTimeout(toastTimer);
  element.textContent = message;
  element.hidden = false;
  toastTimer = setTimeout(() => { element.hidden = true; }, 2500);
}

async function load() {
  catalog.setAttribute("aria-busy", "true");
  try {
    const response = await fetch("./catalog.json");
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    data = await response.json();
    byId("city").innerHTML = data.cities.map(({ id, name }) => `<option value="${id}">${escape(name)}</option>`).join("");
    updateCategories();
  } catch {
    fetchFailed = true;
  }
  render();
}

const initialTheme = read("theme", null);
setTheme(initialTheme === "light" || initialTheme === "dark"
  ? initialTheme
  : (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"));
byId("theme-toggle").addEventListener("click", () => setTheme(document.documentElement.dataset.theme === "light" ? "dark" : "light"));
byId("home-link").addEventListener("click", (event) => { event.preventDefault(); setSavedMode(false); });
byId("saved-toggle").addEventListener("click", () => setSavedMode(!savedMode));
byId("filter-toggle").addEventListener("click", () => setDrawer(filters.dataset.open !== "true"));
for (const id of ["drawer-scrim", "close-filters", "show-results"]) byId(id).addEventListener("click", () => setDrawer(false));
narrow.addEventListener("change", () => setDrawer(false, false));
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && filters.dataset.open === "true") setDrawer(false);
});
form.addEventListener("submit", (event) => event.preventDefault());
form.addEventListener("input", () => { updateBudget(); render(); });
byId("reset-filters").addEventListener("click", reset);
byId("categories").addEventListener("click", (event) => {
  const button = event.target.closest("[data-category]");
  if (!button) return;
  activeCategory = button.dataset.category ? Number(button.dataset.category) : null;
  for (const chip of byId("categories").children) chip.setAttribute("aria-pressed", String(chip === button));
  render();
});
catalog.addEventListener("click", (event) => {
  const button = event.target.closest("button");
  if (!button) return;
  if (button.hasAttribute("data-reset")) return reset();
  if (button.hasAttribute("data-home")) return setSavedMode(false);
  if (button.hasAttribute("data-retry")) return void load();
  if (button.hasAttribute("data-details")) {
    const item = data.events.find(({ id }) => id === Number(button.dataset.details));
    if (item) showDetails(item);
  } else if (button.hasAttribute("data-favorite")) {
    const id = Number(button.dataset.favorite);
    if (favorites.has(id)) favorites.delete(id);
    else favorites.add(id);
    store("favorites", [...favorites]);
    render();
    (catalog.querySelector(`[data-favorite="${id}"]`) ?? byId("saved-toggle")).focus();
  }
});
byId("demo-book").addEventListener("click", () => {
  if (!activeEvent || bookings.has(activeEvent.id)) return;
  bookings.add(activeEvent.id);
  store("bookings", [...bookings]);
  details.close();
  toast("Демо-бронь сохранена.");
});
details.addEventListener("click", (event) => {
  if (event.target === details) details.close();
});

void load();
