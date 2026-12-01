let eventsCache = [];
let activeBox = null;

async function loadBox(box) {
  const section = document.getElementById("gift-box");
  section.setAttribute("aria-busy", "true");
  try {
    const data = await api(`/api/gifts/${encodeURIComponent(box)}`);
    const plural = new Intl.PluralRules("ru").select(data.total);
    const giftLabels = { one: "подарок", few: "подарка", many: "подарков", other: "подарка" };
    const heading = el("div", "box-head");
    heading.append(
      el("h2", "", data.title),
      el("span", "box-count", `${data.total} ${giftLabels[plural]}`),
    );

    const list = el("ul", "gifts");
    data.gifts.forEach((gift) => list.append(renderGift(gift, box, () => loadBox(box))));
    if (!data.gifts.length) list.append(el("li", "muted", "Пока нет подарков в списке."));
    section.replaceChildren(heading, list);
  } catch (error) {
    section.replaceChildren(el("p", "muted", error.message));
  } finally {
    section.removeAttribute("aria-busy");
  }
}

function renderTabs() {
  const tabs = document.getElementById("event-tabs");
  tabs.replaceChildren();
  eventsCache.forEach((event) => {
    const tab = el("button", "event-tab" + (event.id === activeBox ? " active" : ""), event.title);
    tab.type = "button";
    tab.setAttribute("role", "tab");
    tab.setAttribute("aria-selected", event.id === activeBox ? "true" : "false");
    tab.addEventListener("click", () => selectEvent(event.id));
    tabs.append(tab);
  });
}

async function selectEvent(box) {
  activeBox = box;
  renderTabs();
  window.history.replaceState(null, "", `#${encodeURIComponent(box)}`);
  await loadBox(box);
}

async function initEvents() {
  const section = document.getElementById("gift-box");
  try {
    eventsCache = await api("/api/events");
  } catch (error) {
    section.replaceChildren(el("p", "muted", error.message));
    return;
  }
  if (!eventsCache.length) {
    section.replaceChildren(el("p", "muted", "Пока нет событий со списками подарков."));
    return;
  }
  const requested = decodeURIComponent(window.location.hash.slice(1));
  const start = eventsCache.find((event) => event.id === requested) || eventsCache[0];
  activeBox = start.id;
  renderTabs();
  await loadBox(activeBox);
}

initEvents();
