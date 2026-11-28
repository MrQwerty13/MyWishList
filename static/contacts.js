async function load() {
  const list = document.getElementById("contacts");
  list.setAttribute("aria-busy", "true");
  try {
    const contacts = await api("/api/contacts");
    if (!contacts.length) {
      list.replaceChildren(el("li", "muted", "Контактные данные пока не добавлены."));
      return;
    }

    list.replaceChildren(...contacts.map((contact) => {
      const row = el("li", "gift");
      row.append(el("span", "gift-price", contact.label));

      const value = el(contact.link ? "a" : "span", "gift-name", contact.value);
      if (contact.link) {
        value.href = contact.link;
        value.target = "_blank";
        value.rel = "noopener noreferrer";
      }
      row.append(value);
      return row;
    }));
  } catch (error) {
    list.replaceChildren(el("li", "muted", error.message));
  } finally {
    list.removeAttribute("aria-busy");
  }
}

load();
