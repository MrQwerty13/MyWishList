const BOX_IDS = ["birthday", "newyear"];

async function loadBox(box) {
  const section = document.getElementById("box-" + box);
  try {
    const d = await api(`/api/gifts/${box}?limit=5`);
    const head = el("div", "box-head");
    head.append(el("h2", "", d.title));
    const more = el("a", "", `Весь список (${d.total}) →`);
    more.href = "/list/" + box;
    head.append(more);

    const ul = el("ul", "gifts");
    d.gifts.forEach((g) => ul.append(renderGift(g, box, () => loadBox(box))));
    if (!d.gifts.length) ul.append(el("li", "muted", "Пока пусто"));
    section.replaceChildren(head, ul);
  } catch (e) {
    section.textContent = e.message;
  }
}

BOX_IDS.forEach(loadBox);
