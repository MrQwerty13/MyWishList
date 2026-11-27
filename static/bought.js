async function load() {
  const ul = document.getElementById("bought");
  try {
    const items = await api("/api/bought");
    if (!items.length) { ul.replaceChildren(el("li", "muted", "Пока никто ничего не купил")); return; }
    ul.replaceChildren(...items.map((i) => {
      const li = el("li", "gift");
      const main = el("div", "gift-main");
      main.append(el("span", "gift-name", i.name), el("span", "gift-price", i.box_title));
      const side = el("div", "gift-side");
      side.append(el("span", "badge", i.by), document.createElement("br"),
        el("span", "when", new Date(i.at * 1000).toLocaleDateString("ru-RU")));
      li.append(main, side);
      return li;
    }));
  } catch (e) {
    ul.textContent = e.message;
  }
}
load();
