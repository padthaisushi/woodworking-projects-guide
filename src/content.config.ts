import { defineCollection, z } from "astro:content";
import { glob } from "astro/loaders";

export const CATEGORIES = [
  "Beginner Projects",
  "Tools & Materials",
  "Techniques & Skills",
  "Furniture & Storage",
  "General Guides",
] as const;

const articles = defineCollection({
  loader: glob({ pattern: "**/*.md", base: "./src/content/articles" }),
  schema: z.object({
    title: z.string(),
    description: z.string(),
    publishDate: z.coerce.date(),
    // 内容を見直した日（記事冒頭の「Updated」と構造化データの dateModified に使う）
    updatedDate: z.coerce.date().optional(),
    keywords: z.array(z.string()),
    offerKey: z.string(),
    category: z.enum(CATEGORIES),
    // OGP 画像（public/ からの相対パス。例: "images/og/<スラッグ>.png"）。ないときはサイト共通の画像
    image: z.string().optional(),
    // レビュー記事: src/config/reviews.ts のキー（結論ボックス・スコア内訳・良い点/物足りない点を表示）
    reviewKey: z.string().optional(),
    // 結論ボックスに足す「別の選択肢が向く人」の1行（代替案記事用）
    verdictExtra: z.string().optional(),
    // 冒頭オファーボックス（ミッション8）。あるときは冒頭の小さな CTA の代わりにボックスを出し、
    // スコア（reviewKey）は本文の <!-- scores --> の位置に出す。
    offerBox: z
      .object({
        title: z.string().optional(),
        // 悩み→解決のフック（1行）
        hook: z.string().optional(),
        // 60秒要約（5点以内。向く人／向かない人を1行ずつ含める）
        quickTake: z.array(z.string()).min(2).max(5),
        // 比較記事などで2つ目のオファーを1行で出すとき
        secondaryOfferKey: z.string().optional(),
      })
      .optional(),
    faqs: z.array(z.object({ question: z.string(), answer: z.string() })).optional(),
  }),
});

export const collections = { articles };
