(() => {
  const consentCookie = "wishlist_rules_accepted";
  const rulesVisitKey = "wishlist_rules_visit";
  const readRulesVisit = window.location.pathname === "/rules" && sessionStorage.getItem(rulesVisitKey) === "1";
  if (readRulesVisit) sessionStorage.removeItem(rulesVisitKey);

  const accepted = document.cookie.split("; ").some((cookie) => cookie === `${consentCookie}=yes`);
  if (accepted || readRulesVisit) return;

  const overlay = document.createElement("div");
  overlay.className = "rules-consent";
  overlay.innerHTML = `
    <section class="consent-card" role="dialog" aria-modal="true" aria-labelledby="consent-title" aria-describedby="consent-description">
      <div class="consent-mark" aria-hidden="true">М</div>
      <p class="section-kicker">ПЕРЕД ПРОДОЛЖЕНИЕМ</p>
      <h2 id="consent-title">Принимаете ли <a href="/rules">правила</a> пользования сайтом?</h2>
      <p class="consent-copy" id="consent-description">Чтобы пользоваться сайтом, ознакомьтесь с правилами и подтвердите, что принимаете их.</p>
      <div class="consent-actions">
        <button class="btn primary" type="button" data-consent="accept">1. Принять</button>
        <a class="btn consent-study" href="/rules" data-consent="study">2. Изучить правила</a>
        <button class="btn consent-refuse" type="button" data-consent="refuse">3. Отказаться и выйти</button>
      </div>
    </section>
  `;

  const closeConsent = () => {
    document.body.classList.remove("consent-open");
    background.forEach((element) => {
      element.inert = false;
      element.removeAttribute("aria-hidden");
    });
    overlay.remove();
  };

  overlay.querySelector('[data-consent="accept"]').addEventListener("click", () => {
    document.cookie = `${consentCookie}=yes; Max-Age=31536000; Path=/; SameSite=Lax${location.protocol === "https:" ? "; Secure" : ""}`;
    closeConsent();
  });

  overlay.querySelector('[data-consent="study"]').addEventListener("click", (event) => {
    event.preventDefault();
    sessionStorage.setItem(rulesVisitKey, "1");
    window.location.assign("/rules");
  });

  overlay.querySelector('[data-consent="refuse"]').addEventListener("click", () => {
    document.title = "Отказ от правил";
    window.open("", "_self");
    window.close();
    if (!window.closed) window.location.replace("about:blank");
  });

  const background = [...document.body.children].filter((element) => element !== overlay);
  background.forEach((element) => {
    element.inert = true;
    element.setAttribute("aria-hidden", "true");
  });
  document.body.append(overlay);
  document.body.classList.add("consent-open");
  overlay.querySelector('[data-consent="accept"]').focus();
})();
