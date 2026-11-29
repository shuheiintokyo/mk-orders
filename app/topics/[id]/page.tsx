import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { plain } from "../../../lib/news";
import { colorOf, shortDate, storyPath } from "../../../lib/feed";
import { getTopicPage, topicPath, type TopicStory } from "../../../lib/topics";
import { Rich } from "../../../components/NotionBlocks";
import { SiteError, SiteFooter, SiteHeader } from "../../../components/site";
import { SITE } from "../../../lib/social";

// One topic page: overview, key points, every story so far, related topics.
export const revalidate = 1800;
type Props = { params: Promise<{ id: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const t = await getTopicPage((await params).id).catch(() => null);
  if (!t) return { title: "MK Production" };
  const description = t.overview[0] ? plain(t.overview[0]) : t.title;
  return { title: `${t.title} · トピック解説 · MK Production`, description, alternates: { canonical: `${SITE}${topicPath(t)}` }, openGraph: { title: t.title, description, url: `${SITE}${topicPath(t)}`, siteName: "MK Production", type: "article" } };
}

function StoryLine({ s }: { s: TopicStory }) {
  const color = s.topic ? colorOf(s.topic.title) : "var(--brand)";
  const href = s.story ? storyPath(s.story) : s.url;
  const ext = !s.story;
  return (
    <div className="story-row" style={{ "--tc": color } as React.CSSProperties}>
      <span className="row-date">{shortDate(s.date)}</span>
      <span className="row-body">
        <strong>{href ? <a className="stretch" href={href} {...(ext ? { target: "_blank", rel: "noopener noreferrer" } : {})}>{s.headline}</a> : s.headline}</strong>
        {s.note && <span className="row-sum">{s.note}</span>}
        <span className="src">
          {s.topic && <span className="src-k">{s.topic.icon} {s.topic.label}</span>}
          {s.source && (s.url ? <a className="src-v" href={s.url} target="_blank" rel="noopener noreferrer">{s.source} ↗</a> : <span className="src-v">{s.source}</span>)}
          {s.story && s.story.sources > 1 && <span>📰 {s.story.sources}</span>}
        </span>
      </span>
      <span className="row-go" aria-hidden>{ext ? "↗" : "→"}</span>
    </div>
  );
}

export default async function TopicPageView({ params }: Props) {
  const { id } = await params;
  let t;
  try {
    t = await getTopicPage(id);
  } catch (e) {
    return (<div className="pop"><SiteHeader active="topics" /><main className="wrap narrow"><SiteError message={(e as Error).message} /></main></div>);
  }
  if (!t) notFound();
  const updated = t.stories[0]?.date;
  return (
    <div className="pop" style={{ "--tc": "#C04BD8" } as React.CSSProperties}>
      <SiteHeader active="topics" />
      <main className="wrap narrow site">
        <a href="/topics" className="eyebrow" style={{ textDecoration: "none" }}>← 📚 トピック解説 / Topics</a>
        <h1 className="site-title"><span aria-hidden>{t.icon}</span> {t.title}</h1>
        <p className="muted wiki-meta">{t.stories.length}件のニュース · {t.stories.length} stories{updated && <> · 最新 {updated}</>}</p>
        <div className="wiki-overview">{t.overview.map((rt, i) => <p key={i} className={i ? "en" : ""}><Rich rt={rt} /></p>)}</div>
        {t.points.length > 0 && (
          <section className="wiki-points">
            <h2>押さえどころ <small>Key points</small></h2>
            <ul>{t.points.map((rt, i) => <li key={i}><Rich rt={rt} /></li>)}</ul>
          </section>
        )}
        <section className="related">
          <h2>関連ニュース <small>Stories, newest first</small></h2>
          <div className="topic">{t.stories.map((s, i) => <StoryLine key={`${s.date}-${i}`} s={s} />)}</div>
        </section>
        {t.related.length > 0 && (
          <section className="related">
            <h2>関連トピック <small>Related topics</small></h2>
            <nav className="subnav">{t.related.map((r) => <a key={r.id} className="chip" href={topicPath(r)}>{r.icon} {r.title}</a>)}</nav>
          </section>
        )}
        <p className="story-note muted">トピック解説は、毎日のニュースをもとに MK Production が毎週土曜にまとめ直しています。 / Topic pages are rebuilt from our daily news every Saturday.</p>
      </main>
      <SiteFooter />
    </div>
  );
}
