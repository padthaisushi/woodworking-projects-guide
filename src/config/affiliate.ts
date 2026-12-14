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
  // レビュー・代替案・比較記事の冒頭オファーボックス（src/components/OfferBox.astro）の内容
  box?: OfferBoxData;
}

// オファーボックスの図。捏造しないこと:
//   image … 実物の素材（無料サンプルなど）から切り出した画像だけ。caption に出典を書く
//   steps … 販売ページに書かれた構成を、こちらで図解したもの。caption に「自作の図解」と書く
export type OfferVisual =
  | { type: "image"; src: string; alt: string; caption: string; width: number; height: number }
  | {
      type: "steps";
      title: string;
      caption: string;
      steps: { label: string; title: string; text: string; tag?: string }[];
    };

export interface OfferBoxData {
  product: string;
  // 「何が手に入るか」ちょうど3点（販売ページで確認できた内容だけ。結果の約束は書かない）
  gets: string[];
  // 実価格（決済ページで確認した額。一回払いを明記）
  price: string;
  // 比較記事などで、2つ目のオファーとして1行で出すときの短い価格
  priceShort: string;
  guarantee: string;
  priceChecked: string; // YYYY-MM-DD
  // どこで確認したか（例: "the official sales page" / "the official checkout page"）
  checkedWhere: string;
  // 価格の補足（任意の追加商品など）。ボックスの注記に出す
  priceNote?: string;
  // 未使用の開示（外さないこと）
  unusedNote: string;
  // 2つ目のオファーとして出すときの書き出し
  altLead: string;
  visual?: OfferVisual;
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
    box: {
      product: "TedsWoodworking",
      gets: [
        "Plans for furniture, storage, outdoor, sheds, gifts and more",
        "Step-by-step instructions, drawings and cutting lists with each plan",
        "Search, category and difficulty filters to find a project",
      ],
      price: "$67 one-time payment",
      priceShort: "$67 one-time",
      guarantee: "60-day money-back, via ClickBank",
      priceChecked: "2026-12-14",
      checkedWhere: "the official sales page",
      unusedNote: "Research-based review: we haven't bought the library or built from it.",
      altLead: "Want plans for more than sheds?",
      visual: {
        type: "steps",
        title: "What's inside, at a glance",
        caption:
          "Our own diagram of the contents listed on the official sales page (not a screenshot of the members area).",
        steps: [
          { label: "Library", title: "Project categories", text: "Furniture, storage, outdoor & garden, sheds, decor, kitchen, kids, pets" },
          { label: "Each plan", title: "Build documents", text: "Steps, drawings, cutting list and materials list" },
          { label: "Members area", title: "Find a project", text: "Keyword search, category filter, difficulty sort" },
          { label: "Extras", title: "Bonuses", text: "DWG/CAD viewer, woodworking videos, business guide, custom plan request" },
        ],
      },
    },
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
    box: {
      product: "My Shed Plans",
      gets: [
        "Shed plans in many sizes and roof styles (gable, gambrel, hip…)",
        "Materials lists, cut sizes and framing drawings (sample below)",
        "Custom plan requests, plus 4 bonuses incl. 400 general plans",
      ],
      price: "$37 one-time payment",
      priceShort: "$37 one-time",
      guarantee: "60-day money-back, via ClickBank",
      priceChecked: "2026-12-14",
      checkedWhere: "the official checkout page",
      priceNote: "Optional add-ons ($7.95–$14.95) are offered at checkout; you don't need them.",
      unusedNote: "Research-based review: we read the free sample plan but haven't bought the full library.",
      altLead: "Building a shed?",
      visual: {
        type: "image",
        src: "images/figures/my-shed-plans-sample.jpg",
        alt: "Two pages from the free My Shed Plans 8x12 sample: a labeled building section drawing and the start of the materials and cutting list",
        caption:
          "Real pages from the free 8x12 sample plan (RyanShedPlans PDF, pages 9 and 4), cropped by us. Paid plans may differ.",
        width: 1486,
        height: 706,
      },
    },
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
