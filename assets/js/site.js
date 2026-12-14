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


// Archivo progresivo: diez investigaciones visibles y carga de diez más a pedido.
const PAGE_SIZE = 10;
const loadMoreButton = document.getElementById("load-more-posts");
const archiveCount = document.getElementById("archive-count");
let archiveVisible = PAGE_SIZE;
function updateArchivePagination() {
  if (!postCards.length || !loadMoreButton) return;
  const query = searchInput ? normalizeSearch(searchInput.value.trim()) : "";
  const matches = postCards.filter((card) => {
    const haystack = normalizeSearch((card.dataset.search || "") + " " + card.textContent);
    return !query || haystack.includes(query);
  });
  postCards.forEach((card) => {
    const matchIndex = matches.indexOf(card);
    card.hidden = matchIndex < 0 || matchIndex >= archiveVisible;
  });
  if (archiveCount) archiveCount.textContent = query
    ? "Mostrando " + Math.min(archiveVisible, matches.length) + " de " + matches.length + " resultados"
    : "Mostrando " + Math.min(archiveVisible, matches.length) + " de " + matches.length + " investigaciones";
  loadMoreButton.hidden = archiveVisible >= matches.length;
  if (noResults) noResults.hidden = matches.length !== 0;
}
if (loadMoreButton) {
  loadMoreButton.addEventListener("click", () => {
    archiveVisible += PAGE_SIZE;
    updateArchivePagination();
  });
  if (searchInput) searchInput.addEventListener("input", () => {
    archiveVisible = PAGE_SIZE;
    updateArchivePagination();
  });
  updateArchivePagination();
}
