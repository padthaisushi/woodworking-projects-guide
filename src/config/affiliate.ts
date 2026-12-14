// アフィリエイトリンクの一元管理ファイル。
// ClickBankで木工向けオファーが決まりhoplinkを取得したら、このファイルのurlだけを書き換える。
// 記事Markdown本文にはリンクを直書きせず、必ず offerKey 経由でここを参照すること。

export interface AffiliateOffer {
  name: string;
  url: string;
  ctaText: string;
  // CTA の前に置く一言（記事冒頭と末尾で共通）
  pitch: string;
  // 記事冒頭 CTA の太字の書き出し
  topLead: string;
  // 記事中盤 CTA（レビュー記事の <!-- cta --> マーカー）の一文
  midLead: string;
}

export const affiliateOffers: Record<string, AffiliateOffer> = {
  primary: {
    name: "ClickBank Woodworking Plans",
    url: "https://f0e4fcdrkjqhcqwrq73fs--f6v.hop.clickbank.net",
    ctaText: "See the Full Woodworking Plans",
    topLead: "Want ready-made plans for your next build?",
    midLead:
      "If it sounds like a fit for the way you build, you can check the current price and the refund terms on the official page.",
    pitch:
      "TedsWoodworking is a large library of woodworking plans with step-by-step instructions, diagrams and materials lists for projects from beginner to advanced.",
  },
  // My Shed Plans（ClickBank ベンダーID: SHEDPLANS、販売ページ上の名称は RyanShedPlans）。
  // 暗号化ホップリンクは管理画面で発行するため、ここでは affiliate/vendor 指定の形式を使う（2026-12-14 に転送先 myshedplans.com を確認）。
  shedplans: {
    name: "My Shed Plans",
    url: "https://hop.clickbank.net/?affiliate=masashi55k&vendor=SHEDPLANS",
    ctaText: "See the Shed Plans Package",
    topLead: "Planning a shed?",
    midLead:
      "If a shed-focused library fits your project, you can check the current price, the free sample plan, and the refund terms on the official page.",
    pitch:
      "My Shed Plans (sold as RyanShedPlans) is a shed-focused plan library with materials lists, cutting lists and framing drawings, sold for a one-time price through ClickBank.",
  },
};

export function getOffer(offerKey: string): AffiliateOffer {
  const offer = affiliateOffers[offerKey];
  if (!offer) {
    throw new Error(`Unknown affiliate offer key: ${offerKey}`);
  }
  return offer;
}

// ClickBank の tid（トラッキングID）を付けたホップリンクを返す。
// ClickBank の売上レポートで「どの記事のどの位置（冒頭 t / 中盤 m / 末尾 b）から売れたか」が分かる。
// tid は英数字のみ・24文字以内に収める（例: tbuildasimplebookshelf）。
export type CtaPlacement = "top" | "middle" | "bottom";

export function hoplinkWithTid(url: string, placement: CtaPlacement, articleId: string): string {
  const prefix = placement === "top" ? "t" : placement === "middle" ? "m" : "b";
  const tid = (prefix + articleId.replace(/[^a-z0-9]/gi, "")).slice(0, 24);
  const u = new URL(url);
  u.searchParams.set("tid", tid);
  return u.toString();
}
