async function load() {
  const ul = document.getElementById("contacts");
  try {
    const items = await api("/api/contacts");
    ul.replaceChildren(...items.map((c) => {
      const li = el("li", "gift");
      li.append(el("span", "gift-price", c.label));
      const v = el(c.link ? "a" : "span", "gift-name", c.value);
      if (c.link) v.href = c.link;
      li.append(v);
      return li;
    }));
    if (!items.length) ul.append(el("li", "muted", "Заполни contacts.txt"));
  } catch (e) {
    ul.textContent = e.message;
  }
}
load();
