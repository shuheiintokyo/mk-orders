import test from "node:test";
import assert from "node:assert/strict";
import { hash8, storyKey, matches } from "./story-key.js";

test("story key is date + 8 hex and ignores scheme, www and trailing slash", () => {
  const a = storyKey("2026-11-28", "https://www.example.com/a/", "X");
  const b = storyKey("2026-11-28 (土)", "http://example.com/a", "Y");
  assert.match(a, /^2026-11-28-[0-9a-f]{8}$/);
  assert.equal(a, b);
});

test("story key falls back to the headline, and differs by date", () => {
  assert.equal(storyKey("2026-11-28", "", "Hello"), `2026-11-28-${hash8("Hello")}`);
  assert.notEqual(storyKey("2026-11-27", "u", ""), storyKey("2026-11-28", "u", ""));
  assert.match(storyKey("weekly", "u", ""), /^x-/);
});

test("search matches every word, ignoring case and full-width letters", () => {
  assert.ok(matches("Formlabs Form 4 の新レジン", "formlabs レジン"));
  assert.ok(matches("ＭＣＰ server", "mcp"));
  assert.ok(!matches("Formlabs", "formlabs prusa"));
  assert.ok(matches("anything", "  "));
});
