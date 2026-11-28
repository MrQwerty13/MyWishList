async function load() {
  const list = document.getElementById("bought");
  list.setAttribute("aria-busy", "true");
  try {
    const items = await api("/api/bought");
    if (!items.length) {
      list.replaceChildren(el("li", "muted", "Пока никто ничего не купил."));
      return;
    }

    list.replaceChildren(...items.map((item) => {
      const row = el("li", "gift");
      const main = el("div", "gift-main");
      main.append(el("span", "gift-name", item.name), el("span", "gift-price", item.box_title));

      const side = el("div", "gift-side");
      side.append(
        el("span", "badge", item.by),
        document.createElement("br"),
        el("span", "when", new Date(item.at * 1000).toLocaleDateString("ru-RU")),
      );
      row.append(main, side);
      return row;
    }));
  } catch (error) {
    list.replaceChildren(el("li", "muted", error.message));
  } finally {
    list.removeAttribute("aria-busy");
  }
}

load();
