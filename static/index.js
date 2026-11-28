async function loadBox(box) {
  const section = document.getElementById("box-" + box);
  try {
    const d = await api(`/api/gifts/${box}`);
    const head = el("div", "box-head");
    head.append(el("h2", "", d.title));

    const ul = el("ul", "gifts");
    d.gifts.forEach((g) => ul.append(renderGift(g, box, () => loadBox(box))));
    if (!d.gifts.length) ul.append(el("li", "muted", "Пока пусто"));
    section.replaceChildren(head, ul);
  } catch (e) {
    section.textContent = e.message;
  }
}

loadBox("birthday");
