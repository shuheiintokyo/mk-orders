import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { allStories, getTopics, shortDate, storyPath, withVideos, type Story, type Topic } from "../../../lib/feed";
import { getEpisodes } from "../../../lib/youtube";
import { Coverage, DeepDive, SourceLine, StoryRow } from "../../../components/stories";
import { SiteError, SiteFooter, SiteHeader } from "../../../components/site";
import { SITE } from "../../../lib/social";
import { getTopicIndex, topicPath } from "../../../lib/topics";

// One story's own page: a link to share on SNS, and a page search engines can find.
export const revalidate = 1800; // re-read Notion at most every 30 minutes
type Props = { params: Promise<{ key: string }> };

async function find(key: string): Promise<{ s: Story; t: Topic; all: { s: Story; t: Topic }[] } | null> {
  const all = allStories(await getTopics());
  const hit = all.find((x) => x.s.key === key);
  return hit ? { ...hit, all } : null;
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const hit = await find((await params).key).catch(() => null);
  if (!hit) return { title: "MK Production" };
  const { s, t } = hit;
  const description = s.summary || s.headline;
  return {
    title: `${s.headline} · MK Production`,
    description,
    alternates: { canonical: `${SITE}${storyPath(s)}` },
    openGraph: { title: s.headline, description, url: `${SITE}${storyPath(s)}`, siteName: "MK Production", type: "article", publishedTime: s.date, section: t.label },
    twitter: { card: "summary", title: s.headline, description },
  };
}

/** Other stories from the same subject: the ones closest in date, newest first. */
function related(s: Story, t: Topic, max = 5) {
  return t.stories.filter((o) => o.key !== s.key).slice(0, 60)
    .sort((a, b) => Math.abs(Date.parse(a.date) - Date.parse(s.date)) - Math.abs(Date.parse(b.date) - Date.parse(s.date)))
    .slice(0, max)
    .sort((a, b) => (a.date < b.date ? 1 : -1));
}

export default async function StoryPage({ params }: Props) {
  const { key } = await params;
  let hit;
  try {
    hit = await find(key);
  } catch (e) {
    return (<div className="pop"><SiteHeader active="news" /><main className="wrap narrow"><SiteError message={(e as Error).message} /></main></div>);
  }
  if (!hit) notFound();
  const [episodes, wiki] = await Promise.all([getEpisodes().catch(() => []), getTopicIndex().catch(() => [])]);
  const inTopics = wiki.filter((w) => w.stories.some((x) => x.story?.key === hit.s.key));
  const [s] = withVideos([hit.s], episodes);
  const { t } = hit;
  const more = withVideos(related(s, t), episodes);
  const share = `${SITE}${storyPath(s)}`;
  const xShare = `https://x.com/intent/post?text=${encodeURIComponent(s.headline)}&url=${encodeURIComponent(share)}`;
  const thShare = `https://www.threads.net/intent/post?text=${encodeURIComponent(`${s.headline}\n${share}`)}`;
  return (
    <div className="pop" style={{ "--tc": t.color } as React.CSSProperties}>
      <SiteHeader active="news" />
      <main className="wrap narrow site">
        <a href={`/news/${t.slug}`} className="eyebrow" style={{ textDecoration: "none" }}>← {t.icon} {t.label}</a>
        <article className="story-page">
          <div className="pick-top">
            <span className="tag">{t.icon} {t.label}</span>
            <time className="date" dateTime={s.date}>{shortDate(s.date)} <small>{s.date}</small></time>
          </div>
          <h1>{s.headline}</h1>
          <Coverage s={s} />
          {s.summary && <p className="story-sum">{s.summary}</p>}
          <SourceLine s={s} />
          <div className="story-actions">
            {s.url && <a className="btn-orig" href={s.url} target="_blank" rel="noopener noreferrer">元記事を読む ↗ <small>Read the original</small></a>}
            <DeepDive s={s} />
          </div>
          <div className="share">
            <span>シェア / Share</span>
            <a href={xShare} target="_blank" rel="noopener noreferrer">X</a>
            <a href={thShare} target="_blank" rel="noopener noreferrer">Threads</a>
          </div>
          {inTopics.length > 0 && (
            <div className="share">
              <span>📚 トピック解説 / Topics</span>
              {inTopics.map((w) => <a key={w.id} href={topicPath(w)}>{w.icon} {w.title}</a>)}
            </div>
          )}
          <p className="story-note muted">要約は MK Production が複数のメディアの報道をもとに日本語でまとめたものです。詳しくは元記事をご覧ください。<br />Summary written by MK Production from several outlets' reports. See the original article for details.</p>
        </article>
        {more.length > 0 && (
          <section className="related">
            <h2>{t.icon} {t.label}の関連ニュース <small>More in this topic</small></h2>
            <div className="topic">{more.map((o) => <StoryRow key={o.key} s={o} />)}</div>
            <p><a href={`/news/${t.slug}`}>{t.label}のニュースをすべて見る →</a> · <a href="/search">🔍 検索 / Search</a></p>
          </section>
        )}
      </main>
      <SiteFooter />
    </div>
  );
}
