async function api(url, opts) {
  const r = await fetch(url, opts);
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(d.error || "Ошибка");
  return d;
}

function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text) e.textContent = text;
  return e;
}

function renderGift(g, box, reload) {
  const li = el("li", "gift-row" + (g.bought ? " bought" : ""));
  const live = g.link && !g.bought;
  const main = el(live ? "a" : "div", "gift-btn");
  main.append(el("span", "gift-num", g.num + "."), el("span", "gift-name", g.name));
  if (live) {
    main.href = g.link;
    main.target = "_blank";
    main.rel = "noopener noreferrer";
    main.append(el("span", "gift-go", "↗"));
  }
  li.append(main);

  const side = el("div", "gift-side");
  if (g.bought) {
    side.append(el("span", "badge", "Куплено: " + g.bought_by));
  } else {
    const btn = el("button", "btn", "Я куплю");
    btn.onclick = () => {
      const form = el("form", "buy-form");
      const input = el("input");
      input.placeholder = "Твоё имя";
      input.maxLength = 40;
      input.required = true;
      const ok = el("button", "btn primary", "Подтвердить");
      ok.type = "submit";
      const err = el("span", "error");
      form.append(input, ok, err);
      form.onsubmit = async (e) => {
        e.preventDefault();
        try {
          await api("/api/buy", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ box, id: g.id, by: input.value }),
          });
          reload();
        } catch (ex) {
          err.textContent = ex.message;
          setTimeout(reload, 2000);
        }
      };
      side.replaceChildren(form);
      input.focus();
    };
    side.append(btn);
  }
  li.append(side);
  return li;
}
