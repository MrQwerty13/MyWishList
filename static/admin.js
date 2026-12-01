const loginPanel = document.getElementById("login-panel");
const managementPanel = document.getElementById("management-panel");
const loginForm = document.getElementById("login-form");
const loginMessage = document.getElementById("login-message");
const addForm = document.getElementById("add-form");
const deleteForm = document.getElementById("delete-form");
const eventForm = document.getElementById("event-form");
const eventSelect = document.getElementById("event-select");
const giftNumber = document.getElementById("gift-number");

let eventsCache = [];
let currentBox = null;

async function adminRequest(url, options) {
  return api(url, {
    ...options,
    headers: { "Content-Type": "application/json", ...(options?.headers || {}) },
  });
}

function updateEventHeading() {
  const event = eventsCache.find((item) => item.id === currentBox);
  document.getElementById("event-title").textContent = event ? event.title : "Нет событий";
}

function boxQuery() {
  return `?box=${encodeURIComponent(currentBox)}`;
}

async function loadEvents(preferredBox) {
  eventsCache = await adminRequest("/api/events");
  const options = eventsCache.map((event) => new Option(event.title, event.id));
  eventSelect.replaceChildren(...options);
  const preferred = eventsCache.find((event) => event.id === preferredBox);
  currentBox = (preferred || eventsCache[0] || {}).id || null;
  if (currentBox) eventSelect.value = currentBox;
  updateEventHeading();
}

async function loadGifts() {
  if (!currentBox) {
    giftNumber.replaceChildren(new Option("Нет событий", ""));
    document.getElementById("gift-count").textContent = "00";
    return;
  }
  const gifts = await adminRequest(`/api/admin/gifts${boxQuery()}`);
  const options = [new Option("Выберите подарок", "")];
  gifts.forEach((gift) => options.push(new Option(`${gift.num}. ${gift.name}`, gift.num)));
  giftNumber.replaceChildren(...options);
  document.getElementById("gift-count").textContent = String(gifts.length).padStart(2, "0");
}

async function showManagement() {
  loginPanel.hidden = true;
  managementPanel.hidden = false;
  await loadEvents(currentBox);
  await loadGifts();
}

eventSelect.addEventListener("change", async () => {
  currentBox = eventSelect.value || null;
  updateEventHeading();
  const message = document.getElementById("add-message");
  message.textContent = "";
  document.getElementById("delete-message").textContent = "";
  try {
    await loadGifts();
  } catch (error) {
    message.textContent = error.message;
  }
});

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
  if (!currentBox) {
    document.getElementById("add-message").textContent = "Сначала создайте событие.";
    return;
  }
  const button = addForm.querySelector("button[type=submit]");
  const message = document.getElementById("add-message");
  button.disabled = true;
  message.textContent = "";
  try {
    const gift = await adminRequest(`/api/admin/gifts${boxQuery()}`, {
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
    if (error.message.startsWith("Сначала войдите")) {
      managementPanel.hidden = true;
      loginPanel.hidden = false;
    }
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
    await adminRequest(`/api/admin/gifts/${encodeURIComponent(number)}${boxQuery()}`, {
      method: "DELETE",
    });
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

eventForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = eventForm.querySelector("button[type=submit]");
  const message = document.getElementById("event-message");
  button.disabled = true;
  message.textContent = "";
  try {
    const created = await adminRequest("/api/admin/events", {
      method: "POST",
      body: JSON.stringify({ title: eventForm.elements.title.value }),
    });
    message.textContent = `Событие «${created.title}» создано.`;
    eventForm.reset();
    await loadEvents(created.id);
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

adminRequest("/api/admin/session")
  .then((state) => state.authenticated ? showManagement() : undefined)
  .catch((error) => {
    loginMessage.textContent = error.message;
  });
