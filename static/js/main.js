const btn = document.getElementById("btnRandom");
const text = document.getElementById("quoteText");
const author = document.getElementById("quoteAuthor");
const card = document.getElementById("quoteCard");

btn.addEventListener("click", async () => {
  card.classList.remove("show");

  setTimeout(async () => {
    const r = await fetch("/api/quote/random");
    const data = await r.json();

    text.textContent = data.text || "Нет цитат";
    author.textContent = data.author ? "— " + data.author : "";

    card.classList.add("show");
  }, 100);
});

window.addEventListener("load", () => {
  setTimeout(() => card.classList.add("show"), 100);
});
