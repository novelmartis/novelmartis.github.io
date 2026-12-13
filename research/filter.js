const search = document.querySelector("#paper-search");
const status = document.querySelector("#match-count");
const works = Array.from(document.querySelectorAll("[data-search]"));
const years = document.querySelectorAll(".year");

function normalize(text) {
  return text.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase();
}

const searchTerms = works.map(work => normalize(work.dataset.search));

function filterWorks() {
  const terms = normalize(search.value).trim().split(/\s+/).filter(Boolean);
  let count = 0;
  works.forEach((work, index) => {
    const matches = terms.every(term => searchTerms[index].includes(term));
    work.hidden = !matches;
    if (matches) count += 1;
  });
  years.forEach(year => {
    year.hidden = !year.querySelector("[data-search]:not([hidden])");
  });
  const noun = count === 1 ? "work" : "works";
  status.textContent = count ? `${count} ${noun}` : "No matching works";
}

search.addEventListener("input", filterWorks);
document.querySelector(".finder").hidden = false;
filterWorks();
