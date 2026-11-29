import type { Metadata } from "next";
import { plain } from "../../lib/news";
import { getTopicIndex, topicPath } from "../../lib/topics";
import { SiteError, SiteFooter, SiteHeader } from "../../components/site";

// All topic pages: what each one is about, how many stories it holds, when it last got one.
export const revalidate = 1800;
export const metadata: Metadata = {
  title: "トピック解説 / Topics · MK Production",
  description: "毎日のニュースを話題ごとにまとめたトピック解説。概説・押さえどころ・これまでの関連ニュース。",
};

export default async function TopicsPage() {
  let pages;
  try {
    pages = await getTopicIndex();
  } catch (e) {
    return (<div className="pop"><SiteHeader active="topics" /><main className="wrap narrow"><SiteError message={(e as Error).message} /></main></div>);
  }
  pages.sort((a, b) => ((b.stories[0]?.date ?? "") > (a.stories[0]?.date ?? "") ? 1 : -1));
  return (
    <div className="pop" style={{ "--tc": "#C04BD8" } as React.CSSProperties}>
      <SiteHeader active="topics" />
      <main className="wrap narrow site">
        <h1 className="site-title"><span aria-hidden>📚</span> トピック解説 <small>Topics</small></h1>
        <p className="wiki-lead">毎日のニュースを話題ごとに積み上げて、「いま何が起きているか」をまとめています。毎週土曜に更新。<br /><span className="muted">Our daily news, gathered by theme: an overview, the key points, and every story so far. Updated every Saturday.</span></p>
        {pages.length ? (
          <div className="wiki-grid">
            {pages.map((t) => (
              <a key={t.id} className="wiki-card" href={topicPath(t)}>
                <span className="wiki-icon" aria-hidden>{t.icon}</span>
                <b>{t.title}</b>
                {t.overview[0] && <span className="wiki-sum">{plain(t.overview[0])}</span>}
                <small>{t.stories.length}件 · 最新 {t.stories[0]?.date ?? "—"}</small>
              </a>
            ))}
          </div>
        ) : <p className="muted">準備中です / Coming soon</p>}
      </main>
      <SiteFooter />
    </div>
  );
}
