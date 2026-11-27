const box = location.pathname.split("/").pop();

async function load() {
  try {
    const d = await api(`/api/gifts/${box}`);
    document.getElementById("title").textContent = d.title;
    document.title = d.title;
    const ul = document.getElementById("gifts");
    ul.replaceChildren(...d.gifts.map((g) => renderGift(g, box, load)));
    if (!d.gifts.length) ul.append(el("li", "muted", "Пока пусто"));
  } catch (e) {
    document.getElementById("title").textContent = e.message;
  }
}
load();
