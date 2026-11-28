const loginPanel = document.getElementById("login-panel");
const managementPanel = document.getElementById("management-panel");
const loginForm = document.getElementById("login-form");
const loginMessage = document.getElementById("login-message");
const addForm = document.getElementById("add-form");
const deleteForm = document.getElementById("delete-form");
const giftsList = document.getElementById("admin-gifts");
const giftNumber = document.getElementById("gift-number");

async function adminRequest(url, options) {
  return api(url, {
    ...options,
    headers: { "Content-Type": "application/json", ...(options?.headers || {}) },
  });
}

function showManagement() {
  loginPanel.hidden = true;
  managementPanel.hidden = false;
  return loadGifts();
}

async function loadGifts() {
  const gifts = await adminRequest("/api/admin/gifts");
  const options = [new Option("Выберите подарок", "")];
  const rows = gifts.map((gift) => {
    options.push(new Option(`${gift.num}. ${gift.name}`, gift.num));
    const row = el("li", "gift");
    const main = el("div", "gift-main");
    main.append(el("span", "gift-name", `${gift.num}. ${gift.name}`));
    const link = el("a", "gift-link", gift.link || "Ссылка не указана");
    if (gift.link) {
      link.href = gift.link;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
    }
    row.append(main, link);
    return row;
  });

  giftNumber.replaceChildren(...options);
  giftsList.replaceChildren(...rows);
  if (!gifts.length) giftsList.append(el("li", "muted", "Подарков пока нет."));
  document.getElementById("gift-count").textContent = String(gifts.length).padStart(2, "0");
}

loginForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = loginForm.querySelector("button[type=submit]");
  button.disabled = true;
  loginMessage.textContent = "";
  try {
    await adminRequest("/api/admin/login", {
      method: "POST",
      body: JSON.stringify({ password: loginForm.elements.password.value }),
    });
    loginForm.reset();
    await showManagement();
  } catch (error) {
    loginMessage.textContent = error.message;
  } finally {
    button.disabled = false;
  }
});

addForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = addForm.querySelector("button[type=submit]");
  const message = document.getElementById("add-message");
  button.disabled = true;
  message.textContent = "";
  try {
    const gift = await adminRequest("/api/admin/gifts", {
      method: "POST",
      body: JSON.stringify({
        name: addForm.elements.name.value,
        link: addForm.elements.link.value,
      }),
    });
    message.textContent = `Добавлен подарок №${gift.num}.`;
    addForm.reset();
    await loadGifts();
  } catch (error) {
    message.textContent = error.message;
  } finally {
    button.disabled = false;
  }
});

deleteForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const number = giftNumber.value;
  if (!number || !window.confirm(`Удалить подарок №${number}?`)) return;
  const button = deleteForm.querySelector("button[type=submit]");
  const message = document.getElementById("delete-message");
  button.disabled = true;
  message.textContent = "";
  try {
    await adminRequest(`/api/admin/gifts/${encodeURIComponent(number)}`, { method: "DELETE" });
    message.textContent = `Подарок №${number} удалён.`;
    await loadGifts();
  } catch (error) {
    message.textContent = error.message;
    if (error.message.startsWith("Сначала войдите")) {
      managementPanel.hidden = true;
      loginPanel.hidden = false;
    }
  } finally {
    button.disabled = false;
  }
});

document.getElementById("logout-button").addEventListener("click", async () => {
  try {
    await adminRequest("/api/admin/logout", { method: "POST" });
    managementPanel.hidden = true;
    loginPanel.hidden = false;
    document.getElementById("delete-message").textContent = "";
  } catch (error) {
    document.getElementById("delete-message").textContent = error.message;
  }
});

adminRequest("/api/admin/gifts")
  .then(showManagement)
  .catch((error) => {
    if (!error.message.startsWith("Сначала войдите")) loginMessage.textContent = error.message;
  });
