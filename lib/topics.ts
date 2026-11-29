import "server-only";
import { blocks, getHub, pageIcon, plain, type Block, type RichText } from "./news";
import { allStories, getTopics, isWikiTitle, type Story, type Topic } from "./feed";
import { storyKey } from "./story-key";

// Topic pages ("トピック解説"): child pages of the hub's Topics page, written by the Saturday run
// after Shuhei approves. Rules: Notion "MK Production topic pages: rules".
// Pages with （下書き） in the title are drafts and stay hidden; so does anything inside a toggle or grey callout.

export type TopicMeta = { id: string; title: string; icon: string };
export type TopicStory = { date: string; headline: string; note: string; source: string; url: string; story?: Story; topic?: Topic };
export type TopicPage = TopicMeta & { overview: RichText[]; points: RichText[]; stories: TopicStory[]; related: TopicMeta[] };

const isDraft = (title: string) => /下書き|draft/i.test(title);
const clean = (title: string) => title.replace(/[（(]\s*(下書き|draft)\s*[)）]/gi, "").trim();

/** Published topic pages, in the order they appear on the Topics page. */
export async function getTopicList(): Promise<TopicMeta[]> {
  const hub = await getHub();
  const wiki = hub.pages.find((p) => isWikiTitle(p.title));
  if (!wiki) return [];
  const list = await blocks(wiki.id);
  // Direct child pages only: pages inside toggles are kept off the site.
  const pages = list.filter((b) => b.type === "child_page" && !isDraft(b.data.title));
  return Promise.all(pages.map(async (b) => ({ id: b.id.replace(/-/g, ""), title: clean(b.data.title), icon: await pageIcon(b.id).catch(() => "📄") })));
}

/** "2026-11-28 · **Headline** — note · [Source](url)" */
function parseStoryBullet(rt: RichText): Omit<TopicStory, "story" | "topic"> | null {
  const text = plain(rt);
  const date = text.match(/^\s*(\d{4}-\d{2}-\d{2})/)?.[1] ?? "";
  const headline = rt.filter((t: any) => t.annotations?.bold).map((t: any) => t.plain_text).join("").trim(); // eslint-disable-line @typescript-eslint/no-explicit-any
  if (!headline) return null;
  const link = [...rt].reverse().find((t: any) => t.href || t.text?.link?.url); // eslint-disable-line @typescript-eslint/no-explicit-any
  const url = link ? link.href || link.text.link.url : "";
  const source = link ? link.plain_text.trim() : "";
  const after = text.slice(text.indexOf(headline) + headline.length);
  const note = (link ? after.slice(0, after.lastIndexOf(link.plain_text)) : after).replace(/^\s*[—–-]\s*/, "").replace(/\s*[·・]\s*$/, "").trim();
  return { date, headline, note, source, url };
}

const section = (h: string) => (/押さえ|key point/i.test(h) ? "points" : /関連ニュース|stor/i.test(h) ? "stories" : /関連トピック|related/i.test(h) ? "related" : "other");

export async function getTopicPage(id: string): Promise<TopicPage | null> {
  const [list, topics] = await Promise.all([getTopicList(), getTopics()]);
  const meta = list.find((t) => t.id === id);
  if (!meta) return null;
  const all = allStories(topics);
  const byKey = new Map(all.map((x) => [x.s.key, x]));
  const page: TopicPage = { ...meta, overview: [], points: [], stories: [], related: [] };
  let cur = "overview";
  for (const b of (await blocks(id)) as Block[]) {
    if (b.type === "heading_2") { cur = section(plain(b.data.rich_text)); continue; }
    if (b.type === "toggle" || b.type === "callout" || b.type === "child_page") continue;
    const rt = b.data?.rich_text as RichText | undefined;
    if (!rt || !plain(rt).trim()) continue;
    if (cur === "overview" && b.type === "paragraph") page.overview.push(rt);
    else if (cur === "points" && b.type === "bulleted_list_item") page.points.push(rt);
    else if (cur === "stories" && b.type === "bulleted_list_item") {
      const p = parseStoryBullet(rt);
      if (p) { const hit = byKey.get(storyKey(p.date, p.url, p.headline)); page.stories.push({ ...p, story: hit?.s, topic: hit?.t }); }
    } else if (cur === "related" && b.type === "bulleted_list_item") {
      const name = clean(plain(rt));
      const t = list.find((x) => x.title === name && x.id !== id);
      if (t) page.related.push(t);
    }
  }
  page.stories.sort((a, b) => (a.date < b.date ? 1 : a.date > b.date ? -1 : 0));
  return page;
}

/** Every published topic page with its story keys, for the list page and for "topics this story is in". */
export async function getTopicIndex() {
  const list = await getTopicList();
  const pages = await Promise.all(list.map((t) => getTopicPage(t.id).catch(() => null)));
  return pages.filter((p): p is TopicPage => !!p);
}

export const topicPath = (t: { id: string }) => `/topics/${t.id}`;
