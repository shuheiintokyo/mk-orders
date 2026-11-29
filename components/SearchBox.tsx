"use client";
import { useEffect, useMemo, useState } from "react";
import { matches } from "../lib/story-key";

export type Hit = { key: string; href: string; date: string; headline: string; summary: string; source: string; topic: string; icon: string; color: string; sources: number };

const MAX = 100;

/** Search box over every story. The words stay in the address (?q=…) so a search can be shared. */
export default function SearchBox({ hits }: { hits: Hit[] }) {
  const [q, setQ] = useState("");
  const [topic, setTopic] = useState("");
  useEffect(() => {
    const p = new URLSearchParams(window.location.search);
    setQ(p.get("q") ?? "");
    setTopic(p.get("t") ?? "");
  }, []);
  useEffect(() => {
    const p = new URLSearchParams();
    if (q.trim()) p.set("q", q.trim());
    if (topic) p.set("t", topic);
    const qs = p.toString();
    window.history.replaceState(null, "", qs ? `?${qs}` : window.location.pathname);
  }, [q, topic]);

  const topics = useMemo(() => [...new Map(hits.map((h) => [h.topic, h])).values()], [hits]);
  const found = useMemo(
    () => hits.filter((h) => (!topic || h.topic === topic) && matches(`${h.headline} ${h.summary} ${h.source} ${h.topic}`, q)),
    [hits, q, topic],
  );

  return (
    <div className="search">
      <input
        type="search" className="search-box" value={q} onChange={(e) => setQ(e.target.value)} autoFocus
        placeholder="キーワード（例: Formlabs、レジン、MCP） / Keywords" aria-label="検索 / Search"
      />
      <nav className="subnav">
        <button className={`chip${topic ? "" : " on"}`} onClick={() => setTopic("")}>すべて / All</button>
        {topics.map((h) => (
          <button key={h.topic} className={`chip${topic === h.topic ? " on" : ""}`} onClick={() => setTopic(topic === h.topic ? "" : h.topic)}>{h.icon} {h.topic}</button>
        ))}
      </nav>
      <p className="search-count muted">{found.length}件 / {found.length} stories{found.length > MAX ? `（新しい${MAX}件を表示 / showing the newest ${MAX}）` : ""}</p>
      <div className="topic">
        {found.slice(0, MAX).map((h) => (
          <div key={h.key} className="story-row" style={{ "--tc": h.color } as React.CSSProperties}>
            <span className="row-date">{h.date.replace(/^\d{4}-0?(\d+)-0?(\d+).*/, "$1/$2")}</span>
            <span className="row-body">
              <strong><a className="stretch" href={h.href}>{h.headline}</a></strong>
              {h.summary && <span className="row-sum">{h.summary}</span>}
              <span className="src"><span className="src-k">{h.icon} {h.topic}</span>{h.source && <span className="src-v">{h.source}</span>}{h.sources > 1 && <span>📰 {h.sources}</span>}</span>
            </span>
            <span className="row-go" aria-hidden>→</span>
          </div>
        ))}
        {!found.length && <p className="muted" style={{ padding: "var(--sp-5)" }}>見つかりませんでした / Nothing found</p>}
      </div>
    </div>
  );
}
