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
