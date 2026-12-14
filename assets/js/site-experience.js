(() => {
  "use strict";
  const CONSENT_KEY = "tienda-cookie-notice-v1";
  const footer = document.querySelector(".site-footer");
  if (footer) {
    let nav = footer.querySelector(".footer-site-nav");
    if (!nav) {
      nav = document.createElement("nav");
      nav.className = "footer-site-nav";
      nav.setAttribute("aria-label", "Navegación del sitio");
      nav.innerHTML = '<a href="/#investigaciones">Archivo</a><a href="/#categorias">Categorías</a><a href="/biblioteca/">Biblioteca</a><a href="/#mirada">Manifiesto</a>';
      footer.querySelector(".footer-inner, .container")?.appendChild(nav);
    }
    let legal = footer.querySelector(".footer-legal-nav");
    if (!legal) {
      legal = document.createElement("nav");
      legal.className = "footer-legal-nav";
      legal.setAttribute("aria-label", "Privacidad y cookies");
      legal.innerHTML = '<a href="/sobre-el-proyecto/">Sobre el proyecto</a><a href="/criterios-editoriales/">Criterio editorial</a><a href="/privacidad/">Privacidad</a><a href="/cookies/">Cookies</a><button type="button" class="footer-cookie-settings" data-cookie-settings>Preferencias de cookies</button>';
      footer.querySelector(".footer-inner, .container")?.appendChild(legal);
    }
  }

  function buildNotice() {
    if (document.querySelector(".cookie-notice")) return;
    const panel = document.createElement("section");
    panel.className = "cookie-notice";
    panel.setAttribute("role", "dialog");
    panel.setAttribute("aria-modal", "false");
    panel.setAttribute("aria-labelledby", "cookie-notice-title");
    panel.innerHTML = '<div class="cookie-notice-copy"><p class="eyebrow">Una nota sobre tu visita</p><h2 id="cookie-notice-title">Cookies y privacidad</h2><p>Este sitio utiliza tecnologías necesarias para funcionar y herramientas de medición de visitas, como Statcounter, para comprender cómo se utiliza el archivo. Podés conocer qué datos se recogen y cómo se gestionan en nuestra política de cookies y privacidad.</p><p><a href="/cookies/">Leer la política de cookies</a> · <a href="/privacidad/">Leer la política de privacidad</a></p></div><div class="cookie-notice-actions"><button type="button" data-cookie-close>Entendido</button></div>';
    document.body.appendChild(panel);
    panel.querySelector("[data-cookie-close]").addEventListener("click", () => {
      try { localStorage.setItem(CONSENT_KEY, "seen"); } catch (_) {}
      panel.remove();
    });
  }
  function showNotice() {
    let seen = false;
    try { seen = localStorage.getItem(CONSENT_KEY) === "seen"; } catch (_) {}
    if (!seen) buildNotice();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", showNotice, { once: true });
  else showNotice();
  document.addEventListener("click", (event) => {
    if (event.target.closest("[data-cookie-settings]")) {
      try { localStorage.removeItem(CONSENT_KEY); } catch (_) {}
      buildNotice();
    }
  });
})();