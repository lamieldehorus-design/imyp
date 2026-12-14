"use strict";
const yearNode = document.getElementById("year");
if (yearNode) yearNode.textContent = String(new Date().getFullYear());

const searchForm = document.querySelector(".search-form");
const searchInput = document.getElementById("article-search");
const postCards = Array.from(document.querySelectorAll("#post-list .post-card"));
const noResults = document.getElementById("no-results");

function normalizeSearch(value) {
  return value.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLocaleLowerCase("es");
}

function filterPosts() {
  if (!searchInput || !postCards.length) return;
  const query = normalizeSearch(searchInput.value.trim());
  let visible = 0;
  for (const card of postCards) {
    const haystack = normalizeSearch((card.dataset.search || "") + " " + card.textContent);
    const match = !query || haystack.includes(query);
    card.hidden = !match;
    if (match) visible += 1;
  }
  if (noResults) noResults.hidden = visible !== 0;
}

if (searchInput) searchInput.addEventListener("input", filterPosts);
if (searchForm) searchForm.addEventListener("submit", (event) => {
  event.preventDefault();
  filterPosts();
  document.getElementById("post-list")?.scrollIntoView({ behavior: "smooth", block: "start" });
});


/* Selección editorial aleatoria: tres publicaciones distintas por visita. */
const carousel = document.querySelector(".home-carousel");
if (carousel && postCards.length >= 3) {
  const stage = carousel.querySelector("[data-carousel-window]");
  const dotsHost = carousel.querySelector("[data-carousel-dots]");
  const previousButton = carousel.querySelector("[data-carousel-prev]");
  const nextButton = carousel.querySelector("[data-carousel-next]");
  const pauseButton = carousel.querySelector("[data-carousel-pause]");
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  let slides = [];
  let dots = [];
  let activeIndex = 0;
  let timer = null;
  let manuallyPaused = false;
  let hoverPaused = false;
  let focusPaused = false;

  function randomThree(items) {
    const shuffled = items.slice();
    for (let i = shuffled.length - 1; i > 0; i -= 1) {
      const j = Math.floor(Math.random() * (i + 1));
      [shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]];
    }
    return shuffled.slice(0, 3);
  }

  function createSlide(source, index) {
    const titleLink = source.querySelector("h3 a");
    const summary = source.querySelector("p");
    const category = source.querySelector(".post-card-meta span");
    if (!titleLink) return null;

    const article = document.createElement("article");
    article.className = "home-slide";
    article.setAttribute("role", "group");
    article.setAttribute("aria-roledescription", "diapositiva");
    article.setAttribute("aria-label", String(index + 1) + " de 3");
    article.hidden = index !== 0;

    const categoryLine = document.createElement("p");
    categoryLine.className = "slide-category";
    categoryLine.textContent = category ? category.textContent.trim() : "Del archivo";
    article.appendChild(categoryLine);

    const heading = document.createElement("h2");
    const headingLink = document.createElement("a");
    headingLink.href = titleLink.getAttribute("href");
    headingLink.textContent = titleLink.textContent.trim();
    heading.appendChild(headingLink);
    article.appendChild(heading);

    const summaryLine = document.createElement("p");
    summaryLine.className = "slide-summary";
    summaryLine.textContent = summary ? summary.textContent.trim() : "Una investigación del archivo de La Tienda de Antigüedades.";
    article.appendChild(summaryLine);

    const readLink = document.createElement("a");
    readLink.className = "slide-read";
    readLink.href = titleLink.getAttribute("href");
    readLink.appendChild(document.createTextNode("Abrir esta investigación "));
    const arrow = document.createElement("span");
    arrow.setAttribute("aria-hidden", "true");
    arrow.textContent = "↗";
    readLink.appendChild(arrow);
    article.appendChild(readLink);
    return article;
  }

  function renderDots() {
    dotsHost.replaceChildren();
    dots = slides.map((slide, index) => {
      const dot = document.createElement("button");
      dot.type = "button";
      dot.className = "carousel-dot";
      dot.setAttribute("aria-label", "Mostrar investigación " + (index + 1));
      dot.setAttribute("aria-current", index === activeIndex ? "true" : "false");
      dot.addEventListener("click", () => showSlide(index));
      dotsHost.appendChild(dot);
      return dot;
    });
  }

  function showSlide(index) {
    if (!slides.length) return;
    activeIndex = (index + slides.length) % slides.length;
    slides.forEach((slide, i) => {
      slide.hidden = i !== activeIndex;
      slide.classList.toggle("is-active", i === activeIndex);
    });
    dots.forEach((dot, i) => dot.setAttribute("aria-current", i === activeIndex ? "true" : "false"));
  }

  function stopTimer() {
    if (timer !== null) {
      window.clearInterval(timer);
      timer = null;
    }
  }

  function startTimer() {
    stopTimer();
    if (manuallyPaused || hoverPaused || focusPaused || reducedMotion.matches || document.hidden) return;
    timer = window.setInterval(() => showSlide(activeIndex + 1), 3000);
  }

  function pauseOnHover() {
    hoverPaused = true;
    stopTimer();
  }

  function resumeFromHover() {
    hoverPaused = false;
    startTimer();
  }

  function pauseOnFocus() {
    focusPaused = true;
    stopTimer();
  }

  function resumeFromFocus(event) {
    if (!carousel.contains(event.relatedTarget)) {
      focusPaused = false;
      startTimer();
    }
  }

  const selected = randomThree(postCards);
  const generated = selected.map((source, index) => createSlide(source, index)).filter(Boolean);
  if (generated.length === 3) {
    stage.replaceChildren(...generated);
    slides = generated;
    renderDots();
    showSlide(0);
    startTimer();

    previousButton?.addEventListener("click", () => { showSlide(activeIndex - 1); startTimer(); });
    nextButton?.addEventListener("click", () => { showSlide(activeIndex + 1); startTimer(); });
    pauseButton?.addEventListener("click", () => {
      manuallyPaused = !manuallyPaused;
      pauseButton.setAttribute("aria-pressed", String(manuallyPaused));
      pauseButton.textContent = manuallyPaused ? "Reanudar" : "Pausar";
      startTimer();
    });
    carousel.addEventListener("pointerenter", pauseOnHover);
    carousel.addEventListener("pointerleave", resumeFromHover);
    carousel.addEventListener("focusin", pauseOnFocus);
    carousel.addEventListener("focusout", resumeFromFocus);
    document.addEventListener("visibilitychange", startTimer);
    reducedMotion.addEventListener?.("change", startTimer);
  }
}
