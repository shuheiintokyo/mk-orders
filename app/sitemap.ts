import type { MetadataRoute } from "next";
import { allStories, getTopics, storyPath } from "../lib/feed";
import { getHub } from "../lib/news";
import { SITE } from "../lib/social";
import { getTopicList, topicPath } from "../lib/topics";

// Pages for search engines: the public pages, each subject and every story.
export const revalidate = 1800;

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  const base: MetadataRoute.Sitemap = [{ url: `${SITE}/` }, { url: `${SITE}/search` }, { url: `${SITE}/contact` }];
  try {
    const [hub, topics, wiki] = await Promise.all([getHub(), getTopics(), getTopicList().catch(() => [])]);
    const day = (d: string) => (/^\d{4}-\d{2}-\d{2}/.test(d) ? new Date(d.slice(0, 10)) : undefined);
    return [
      ...base,
      { url: `${SITE}/topics` },
      ...wiki.map((t) => ({ url: `${SITE}${topicPath(t)}` })),
      ...hub.pages.filter((p) => !/トピック解説|^topics\b/i.test(p.title)).map((p) => ({ url: `${SITE}/news/${p.slug}` })),
      ...allStories(topics).map(({ s }) => ({ url: `${SITE}${storyPath(s)}`, lastModified: day(s.date) })),
    ];
  } catch {
    return base;
  }
}
