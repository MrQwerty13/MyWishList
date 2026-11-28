async function api(url, opts) {
  const response = await fetch(url, opts);
  let data = {};
  try {
    data = await response.json();
  } catch {
    data = {};
  }
  if (!response.ok) throw new Error(data.error || "Не удалось загрузить данные");
  return data;
}

function el(tag, cls, text) {
  const element = document.createElement(tag);
  if (cls) element.className = cls;
  if (text !== undefined) element.textContent = text;
  return element;
}

function renderGift(gift, box, reload) {
  const item = el("li", "gift-row" + (gift.bought ? " bought" : ""));
  const hasLink = gift.link && !gift.bought;
  const main = el(hasLink ? "a" : "div", "gift-btn");
  main.append(el("span", "gift-num", `${gift.num}.`), el("span", "gift-name", gift.name));

  if (hasLink) {
    main.href = gift.link;
    main.target = "_blank";
    main.rel = "noopener noreferrer";
    main.append(el("span", "gift-go", "↗"));
  }
  item.append(main);

  const side = el("div", "gift-side");
  if (gift.bought) {
    side.append(el("span", "badge", `Куплено: ${gift.bought_by}`));
  } else {
    const buyButton = el("button", "btn", "Я куплю");
    buyButton.type = "button";
    buyButton.addEventListener("click", () => {
      const form = el("form", "buy-form");
      const input = el("input");
      input.type = "text";
      input.placeholder = "Ваше имя";
      input.setAttribute("aria-label", "Ваше имя");
      input.maxLength = 40;
      input.required = true;

      const submit = el("button", "btn primary", "Подтвердить");
      submit.type = "submit";
      const error = el("span", "error");
      error.setAttribute("role", "alert");
      form.append(input, submit, error);
      form.addEventListener("submit", async (event) => {
        event.preventDefault();
        submit.disabled = true;
        submit.textContent = "Отправляем…";
        error.textContent = "";
        try {
          await api("/api/buy", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ box, id: gift.id, by: input.value }),
          });
          await reload();
        } catch (exception) {
          error.textContent = exception.message;
          submit.disabled = false;
          submit.textContent = "Подтвердить";
          if (exception.message.startsWith("Уже куплено:")) {
            window.setTimeout(reload, 1600);
          }
        }
      });
      side.replaceChildren(form);
      input.focus();
    });
    side.append(buyButton);
  }
  item.append(side);
  return item;
}

document.querySelectorAll(".site-nav a").forEach((link) => {
  if (link.pathname === window.location.pathname) {
    link.classList.add("active");
    link.setAttribute("aria-current", "page");
  }
});
