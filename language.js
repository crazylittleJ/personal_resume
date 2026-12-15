// Without JavaScript the static links still open the other language.
const languageLink = document.querySelector(".languages a");
const entries = document.querySelectorAll("section, #experience article");

languageLink.addEventListener("click", () => {
  const offset = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop);
  let id = "";
  for (const entry of entries) {
    if (entry.getBoundingClientRect().top > offset + 5) break;
    id = entry.id;
  }
  const atBottom = window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2;
  languageLink.hash = atBottom ? "achievements" : id;
});
