// 関連記事の選定ロジック。
// 以前は keywords の完全一致 + 同カテゴリ + 新しい順で選んでいたため、完全一致がほぼ起きず
// 「同カテゴリの新しい記事」ばかりが選ばれ、古い記事が関連記事から一度もリンクされない孤立状態になっていた。
// ここではタイトル・キーワード・説明文の単語を TF-IDF で比べ、内容が近い記事を選ぶ。
import type { CollectionEntry } from "astro:content";

type Article = CollectionEntry<"articles">;

const STOPWORDS = new Set(
  "a an and are as at be by can do does for from how i in is it its my of on or not the their them this to vs what when why with you your".split(" ")
);

function tokens(a: Article): string[] {
  const text = [a.data.title, a.data.title, ...a.data.keywords, a.data.description].join(" ").toLowerCase();
  return text
    .split(/[^a-z0-9]+/)
    .filter((t) => t.length > 1 && !STOPWORDS.has(t))
    .map((t) => (t.length > 4 && t.endsWith("s") && !t.endsWith("ss") ? t.slice(0, -1) : t));
}

// 同点のときに毎回同じ記事（新しい記事）へ偏らないよう、ペアごとに決まった値でばらす
function pairHash(x: string, y: string): number {
  let h = 2166136261;
  for (const c of `${x}|${y}`) h = Math.imul(h ^ c.charCodeAt(0), 16777619);
  return (h >>> 0) / 2 ** 32;
}

export function buildRelatedMap(all: Article[], count = 4): Map<string, Article[]> {
  const docs = all.map((a) => ({ a, toks: tokens(a) }));
  const df = new Map<string, number>();
  for (const d of docs) for (const t of new Set(d.toks)) df.set(t, (df.get(t) ?? 0) + 1);
  const n = docs.length;
  const vecs = docs.map((d) => {
    const v = new Map<string, number>();
    for (const t of d.toks) v.set(t, (v.get(t) ?? 0) + 1);
    let norm = 0;
    for (const [t, tf] of v) {
      const w = tf * Math.log(1 + n / (df.get(t) ?? 1));
      v.set(t, w);
      norm += w * w;
    }
    norm = Math.sqrt(norm) || 1;
    for (const [t, w] of v) v.set(t, w / norm);
    return v;
  });

  const map = new Map<string, Article[]>();
  docs.forEach((d, i) => {
    const scored = docs
      .map((o, j) => {
        if (i === j) return null;
        let sim = 0;
        for (const [t, w] of vecs[i]) sim += w * (vecs[j].get(t) ?? 0);
        const sameCat = o.a.data.category === d.a.data.category ? 0.1 : 0;
        return { a: o.a, score: sim + sameCat + pairHash(d.a.id, o.a.id) * 0.01 };
      })
      .filter((x): x is { a: Article; score: number } => x !== null)
      .sort((x, y) => y.score - x.score);
    map.set(d.a.id, scored.slice(0, count).map((x) => x.a));
  });
  return map;
}
