// レビュー記事の「結論ボックス」「スコア内訳」「良い点／物足りない点」のデータ。
// レビュー記事と代替案記事が同じ値を表示するよう、ここに一元化する（記事 frontmatter の reviewKey で参照）。
// スコアは未使用（research-based）での評価。販売ページの宣伝文句ではなく、確認できた事実だけで付ける。
// 総合スコア = 各評価軸の単純平均（小数第1位に四捨五入）。過大にしないこと。

export interface ReviewCriterion {
  name: string;
  score: number; // 10点満点、0.5刻み
  note: string;
}

export interface ReviewData {
  product: string;
  priceChecked: string; // 販売ページを直接URLで確認した日（YYYY-MM-DD）
  price: string;
  guarantee: string;
  bestFor: string;
  criteria: ReviewCriterion[];
  scoreBasis: string;
  pros: string[];
  cons: string[];
}

export const reviews: Record<string, ReviewData> = {
  teds: {
    product: "TedsWoodworking",
    priceChecked: "2026-12-14",
    price: "$67 one-time for lifetime access (the sales page says the standard price is moving to $39/month)",
    guarantee: "60-day money-back guarantee, processed by ClickBank",
    bestFor: "Builders who know the basics and want a large, searchable pile of project ideas with drawings and cut lists",
    criteria: [
      {
        name: "Range of projects",
        score: 8,
        note: "Many categories from small gifts to sheds, plus a difficulty filter, according to the sales page. The 16,000 plan count can't be checked.",
      },
      {
        name: "Ease of following",
        score: 6,
        note: "Plans come with drawings and cut lists, but a library this large is unlikely to be uniform, so expect to check each plan before cutting.",
      },
      {
        name: "Value for the price",
        score: 7.5,
        note: "One payment for the whole library can beat buying several single plans. Less useful if you only want one or two projects.",
      },
      {
        name: "Guarantee & support",
        score: 7,
        note: "A 60-day refund window and a custom plan request, but no one teaches you technique.",
      },
      {
        name: "Sales page honesty",
        score: 4.5,
        note: "Plan counts and \"built and tested\" claims we can't verify, figures that don't add up, and heavy urgency.",
      },
    ],
    scoreBasis:
      "The overall score is the simple average of the five criteria, rounded to one decimal place. We scored from the official sales page (checked 2026-12-14), not from building projects from the library, and we cap every criterion at 8 when we haven't used the product.",
    pros: [
      "A very wide range of project ideas in one place",
      "Drawings with cutting and materials lists",
      "Search, category, and difficulty filters",
      "One-time price at the time we checked",
      "60-day refund window to open plans and judge them",
    ],
    cons: [
      "Plan count and \"tested\" claims can't be verified",
      "Quality likely varies from plan to plan",
      "Heavy urgency on the sales page",
      "Bonuses (CAD viewer, business guide) many won't use",
      "Plans don't teach technique",
    ],
  },
  shedplans: {
    product: "My Shed Plans (RyanShedPlans)",
    priceChecked: "2026-12-14",
    price: "$37 one-time on the checkout page (the sales page shows a $97 \"retail\" price and says it may rise to $297); optional add-ons from $7.95 to $14.95",
    guarantee: "60-day money-back guarantee, processed by ClickBank",
    bestFor: "Someone set on building a shed or small outbuilding who can read framing drawings and will check a plan's numbers before buying lumber",
    criteria: [
      {
        name: "Shed range & focus",
        score: 7.5,
        note: "Shed-only library covering many sizes and roof styles (gable, gambrel, hip, saltbox and more), according to the sales page. The 12,000 plan count can't be checked.",
      },
      {
        name: "Ease of following",
        score: 6.5,
        note: "The free 8x12 sample has a full materials list, cut sizes in the steps and clear framing drawings, but also a few mismatches between the text, the drawings and the list.",
      },
      {
        name: "Value for the price",
        score: 7.5,
        note: "$37 is small next to the materials for even a small shed. Less compelling if one free plan already covers the shed you want.",
      },
      {
        name: "Guarantee & support",
        score: 7,
        note: "60-day refund window through ClickBank and a custom plan request (promised within two weeks), but no one checks your foundation or local rules.",
      },
      {
        name: "Sales page honesty",
        score: 3.5,
        note: "\"Build ANY shed in a weekend with zero experience\", a claim that one person designed all 12,000 plans, three different \"full\" prices, and testimonials we can't check.",
      },
    ],
    scoreBasis:
      "The overall score is the simple average of the five criteria, rounded to one decimal place. We scored from the official sales page, the checkout page and the free 8x12 sample plan (all checked 2026-12-14), not from building a shed from the paid library, and we cap every criterion at 8 when we haven't used the product.",
    pros: [
      "Focused on sheds and outbuildings, with many roof styles",
      "Free 30-page sample plan you can judge before buying",
      "Sample includes a materials list, fasteners and framing drawings",
      "Low one-time price at the time we checked",
      "60-day refund window and a custom plan request",
    ],
    cons: [
      "Plan count and \"designed by me\" claims can't be verified",
      "Sample plan has a few text vs. drawing mismatches",
      "Sales page oversells how easy and fast a shed is",
      "Three different \"full\" prices and upsells at checkout",
      "Doesn't cover permits, codes or your site conditions",
    ],
  },
};

export function getReview(key: string): ReviewData {
  const r = reviews[key];
  if (!r) throw new Error(`Unknown review key: ${key}`);
  return r;
}

export function overallScore(r: ReviewData): number {
  const avg = r.criteria.reduce((s, c) => s + c.score, 0) / r.criteria.length;
  return Math.round(avg * 10) / 10;
}
