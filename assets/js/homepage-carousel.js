(() => {
  "use strict";
  const carousel = document.querySelector(".home-carousel");
  if (!carousel) return;

  const stage = carousel.querySelector("[data-carousel-window]");
  const dotsHost = carousel.querySelector("[data-carousel-dots]");
  const previous = carousel.querySelector("[data-carousel-prev]");
  const next = carousel.querySelector("[data-carousel-next]");
  const pause = carousel.querySelector("[data-carousel-pause]");
  if (!stage || !dotsHost || !previous || !next || !pause) return;

  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const cards = Array.from(document.querySelectorAll("#post-list .post-card"));
  let slides = Array.from(stage.querySelectorAll("[data-home-slide]"));
  let dots = [];
  let active = 0;
  let timer = null;
  let pausedByUser = false;
  let hovered = false;
  let focused = false;

  function shuffleThree(items) {
    const pool = items.slice();
    for (let i = pool.length - 1; i > 0; i -= 1) {
      const j = Math.floor(Math.random() * (i + 1));
      [pool[i], pool[j]] = [pool[j], pool[i]];
    }
    return pool.slice(0, 3);
  }

  function makeSlide(card, index) {
    const title = card.querySelector("h3 a");
    if (!title) return null;
    const category = card.querySelector(".post-card-meta span");
    const summary = card.querySelector(":scope > p") || card.querySelector("p");
    const article = document.createElement("article");
    article.className = "home-slide";
    article.setAttribute("role", "group");
    article.setAttribute("aria-roledescription", "diapositiva");
    article.setAttribute("aria-label", (index + 1) + " de 3");
    article.hidden = index !== 0;

    const label = document.createElement("p");
    label.className = "slide-category";
    label.textContent = category ? category.textContent.trim() : "Del archivo";
    article.appendChild(label);

    const heading = document.createElement("h2");
    const headingLink = document.createElement("a");
    headingLink.href = title.getAttribute("href");
    headingLink.textContent = title.textContent.trim();
    heading.appendChild(headingLink);
    article.appendChild(heading);

    const description = document.createElement("p");
    description.className = "slide-summary";
    description.textContent = summary ? summary.textContent.trim() : "Una investigación del archivo de La Tienda de Antigüedades.";
    article.appendChild(description);

    const read = document.createElement("a");
    read.className = "slide-read";
    read.href = title.getAttribute("href");
    read.append("Abrir esta investigación ");
    const arrow = document.createElement("span");
    arrow.setAttribute("aria-hidden", "true");
    arrow.textContent = "↗";
    read.appendChild(arrow);
    article.appendChild(read);
    return article;
  }

  function paintDots() {
    dotsHost.replaceChildren();
    dots = slides.map((slide, index) => {
      const dot = document.createElement("button");
      dot.type = "button";
      dot.className = "carousel-dot";
      dot.setAttribute("aria-label", "Mostrar investigación " + (index + 1));
      dot.addEventListener("click", () => {
        show(index);
        restartTimer();
      });
      dotsHost.appendChild(dot);
      return dot;
    });
  }

  function show(index) {
    if (!slides.length) return;
    active = (index + slides.length) % slides.length;
    slides.forEach((slide, i) => {
      slide.hidden = i !== active;
      slide.classList.toggle("is-active", i === active);
      slide.setAttribute("aria-hidden", String(i !== active));
    });
    dots.forEach((dot, i) => {
      dot.setAttribute("aria-current", String(i === active));
    });
  }

  function stopTimer() {
    if (timer !== null) window.clearInterval(timer);
    timer = null;
  }

  function startTimer() {
    stopTimer();
    if (pausedByUser || hovered || focused || reduceMotion.matches || document.hidden) return;
    timer = window.setInterval(() => show(active + 1), 5000);
  }

  function restartTimer() {
    startTimer();
  }

  const selected = shuffleThree(cards);
  const generated = selected.map(makeSlide).filter(Boolean);
  if (generated.length === 3) {
    stage.replaceChildren(...generated);
    slides = generated;
  }

  if (slides.length < 2) {
    previous.hidden = true;
    next.hidden = true;
    pause.hidden = true;
    return;
  }

  paintDots();
  show(0);

  previous.addEventListener("click", () => {
    show(active - 1);
    restartTimer();
  });
  next.addEventListener("click", () => {
    show(active + 1);
    restartTimer();
  });
  pause.addEventListener("click", () => {
    pausedByUser = !pausedByUser;
    pause.setAttribute("aria-pressed", String(pausedByUser));
    pause.textContent = pausedByUser ? "Reanudar" : "Pausar";
    startTimer();
  });

  carousel.addEventListener("pointerenter", () => {
    hovered = true;
    stopTimer();
  });
  carousel.addEventListener("pointerleave", () => {
    hovered = false;
    startTimer();
  });
  carousel.addEventListener("focusin", () => {
    focused = true;
    stopTimer();
  });
  carousel.addEventListener("focusout", (event) => {
    if (!carousel.contains(event.relatedTarget)) {
      focused = false;
      startTimer();
    }
  });
  document.addEventListener("visibilitychange", startTimer);
  reduceMotion.addEventListener?.("change", startTimer);
  startTimer();
})();
