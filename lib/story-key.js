// A short, stable address for one story: "2026-11-28-1a2b3c4d".
// Built from the date and the original article link (or the headline when there is no link),
// so it stays the same even if the News Watch run rewrites the Notion page.

/** FNV-1a 32-bit hash as 8 hex characters. */
export function hash8(text) {
  let h = 0x811c9dc5;
  for (const ch of String(text)) {
    h ^= ch.codePointAt(0);
    h = Math.imul(h, 0x01000193) >>> 0;
  }
  return h.toString(16).padStart(8, "0");
}

export function storyKey(date, url, headline) {
  const day = (String(date).match(/\d{4}-\d{2}-\d{2}/) || ["x"])[0];
  const basis = (url || "").replace(/^https?:\/\/(www\.)?/, "").replace(/\/$/, "") || (headline || "").trim();
  return `${day}-${hash8(basis)}`;
}

/** Words in a search box: every word must appear somewhere in the text (any case, any width). */
export function matches(text, query) {
  const norm = (s) => String(s).normalize("NFKC").toLowerCase();
  const hay = norm(text);
  return norm(query).split(/\s+/).filter(Boolean).every((w) => hay.includes(w));
}
