import { allStories, getTopics, storyPath } from "../../lib/feed";
import { SITE } from "../../lib/social";

// RSS feed of the newest stories, for feed readers (and later a newsletter tool).
export const revalidate = 1800;

const esc = (s: string) => s.replace(/[<>&'"]/g, (c) => ({ "<": "&lt;", ">": "&gt;", "&": "&amp;", "'": "&apos;", '"': "&quot;" })[c]!);
// A News Watch day is published around 21:00 Japan time.
const pubDate = (d: string) => (/^\d{4}-\d{2}-\d{2}/.test(d) ? new Date(`${d.slice(0, 10)}T21:00:00+09:00`).toUTCString() : "");

export async function GET() {
  // If Notion can't be read (no token in a preview build, or Notion is down), serve an empty feed
  // instead of failing; the next refresh (at most 30 minutes) fills it in.
  const stories = allStories(await getTopics().catch(() => [])).slice(0, 50);
  const items = stories.map(({ s, t }) => {
    const link = `${SITE}${storyPath(s)}`;
    const body = [s.summary, s.source && `出典 / Source: ${s.source}`, s.url && `元記事 / Original: ${s.url}`].filter(Boolean).join("\n");
    const date = pubDate(s.date);
    return `  <item>
    <title>${esc(s.headline)}</title>
    <link>${esc(link)}</link>
    <guid isPermaLink="true">${esc(link)}</guid>
    <category>${esc(t.label)}</category>${date ? `\n    <pubDate>${date}</pubDate>` : ""}
    <description>${esc(body)}</description>
  </item>`;
  });
  const xml = `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>MK Production · ニュース</title>
  <link>${SITE}/</link>
  <atom:link href="${SITE}/feed.xml" rel="self" type="application/rss+xml" />
  <description>3Dプリント・ものづくり・AI設計の最新ニュースを、日本語の要約と出典つきで。</description>
  <language>ja</language>
${items.join("\n")}
</channel>
</rss>
`;
  return new Response(xml, { headers: { "Content-Type": "application/rss+xml; charset=utf-8", "Cache-Control": "public, max-age=0, s-maxage=1800" } });
}
