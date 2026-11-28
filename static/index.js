async function loadBox(box) {
  const section = document.getElementById(`box-${box}`);
  section.setAttribute("aria-busy", "true");
  try {
    const data = await api(`/api/gifts/${box}`);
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

loadBox("birthday");
