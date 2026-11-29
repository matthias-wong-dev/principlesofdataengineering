// Search results page, using the Pagefind index built into /pagefind/.
const input = document.getElementById("pd-search-input");
const status = document.getElementById("pd-search-status");
const list = document.getElementById("pd-search-results");

let pagefind;
async function engine() {
  if (!pagefind) {
    pagefind = await import("/pagefind/pagefind.js");
    await pagefind.options({ excerptLength: 30 });
  }
  return pagefind;
}

function escapeHtml(text) {
  return String(text).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
}

let latest = 0;
async function run(query) {
  const ticket = ++latest;
  const url = new URL(window.location);
  if (query) url.searchParams.set("q", query); else url.searchParams.delete("q");
  history.replaceState(null, "", url);

  if (!query.trim()) {
    list.innerHTML = "";
    status.textContent = "";
    return;
  }
  const pf = await engine();
  const search = await pf.debouncedSearch(query, {}, 200);
  if (search === null || ticket !== latest) return;  // superseded by a newer query
  const results = await Promise.all(search.results.slice(0, 20).map((r) => r.data()));
  if (ticket !== latest) return;

  status.textContent = search.results.length
    ? `${search.results.length} chapter${search.results.length === 1 ? "" : "s"} mention “${query}”.`
    : `Nothing in the book matches “${query}”.`;
  list.innerHTML = results.map((r) => {
    // Link to the section with the most matches, and show its excerpt.
    const section = (r.sub_results || [])
      .filter((s) => s.url !== r.url)
      .sort((a, b) => (b.locations || []).length - (a.locations || []).length)[0];
    const href = section ? section.url : r.url;
    const where = section ? ` · ${escapeHtml(section.title)}` : "";
    const excerpt = section ? section.excerpt : r.excerpt;
    return `<li><a href="${escapeHtml(href)}">
      <span class="pd-label">${escapeHtml(r.meta.part || "")}${where}</span>
      <span class="pd-search-title">${escapeHtml(r.meta.title || r.url)}</span>
      <span class="pd-search-excerpt">${excerpt}</span>
    </a></li>`;
  }).join("");
}

input.addEventListener("input", () => run(input.value));
const initial = new URLSearchParams(window.location.search).get("q") || "";
input.value = initial;
if (initial) run(initial);
