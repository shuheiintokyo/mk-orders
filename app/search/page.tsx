import type { Metadata } from "next";
import { allStories, getTopics, storyPath } from "../../lib/feed";
import { SiteError, SiteFooter, SiteHeader } from "../../components/site";
import SearchBox, { type Hit } from "../../components/SearchBox";

// Search every story on the site. The list is small, so the browser filters it; no search service needed.
export const revalidate = 1800; // re-read Notion at most every 30 minutes
export const metadata: Metadata = { title: "検索 / Search · MK Production", description: "MK Production のニュースを検索 / Search MK Production news" };

export default async function SearchPage() {
  let hits: Hit[];
  try {
    hits = allStories(await getTopics()).map(({ s, t }) => ({
      key: s.key, href: storyPath(s), date: s.date, headline: s.headline, summary: s.summary,
      source: s.source || s.domain, topic: t.label, icon: t.icon, color: t.color, sources: s.sources,
    }));
  } catch (e) {
    return (<div className="pop"><SiteHeader active="search" /><main className="wrap narrow"><SiteError message={(e as Error).message} /></main></div>);
  }
  return (
    <div className="pop">
      <SiteHeader active="search" />
      <main className="wrap narrow site">
        <h1 className="site-title"><span aria-hidden>🔍</span> 検索 <small>Search</small></h1>
        <SearchBox hits={hits} />
      </main>
      <SiteFooter />
    </div>
  );
}
