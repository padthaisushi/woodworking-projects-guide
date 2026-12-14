export const CATEGORY_SLUGS: Record<string, string> = {
  "Beginner Projects": "beginner-projects",
  "Tools & Materials": "tools-materials",
  "Techniques & Skills": "techniques-skills",
  "Furniture & Storage": "furniture-storage",
  "General Guides": "general-guides",
};

// カテゴリページ（/category/<slug>/）の見出し・説明文
export const CATEGORY_INFO: Record<string, { heading: string; description: string }> = {
  "Beginner Projects": {
    heading: "Beginner Woodworking Projects",
    description:
      "Easy woodworking projects for beginners: a wooden box, wall shelf, birdhouse, planter box, phone stand and bookends, many buildable with basic hand tools.",
  },
  "Tools & Materials": {
    heading: "Woodworking Tools & Materials",
    description:
      "What beginners actually need: essential woodworking tools, hand tools vs power tools, the best wood to start with, and how to choose the right wood glue.",
  },
  "Techniques & Skills": {
    heading: "Woodworking Techniques & Skills",
    description:
      "Core woodworking skills explained step by step: measuring and marking, sanding, basic joinery, driving screws without splitting, and finishing wood.",
  },
  "Furniture & Storage": {
    heading: "DIY Furniture & Storage Builds",
    description:
      "Simple furniture and storage builds for hobbyists: a bookshelf that won't sag, a storage bench with a hinged lid, and a sturdy outdoor table.",
  },
  "General Guides": {
    heading: "General Woodworking Guides",
    description:
      "Big-picture woodworking guides for beginners: setting up a small workshop, shop safety, and the most common beginner mistakes and how to avoid them.",
  },
};

export function categorySlug(category: string): string {
  return CATEGORY_SLUGS[category] ?? category.toLowerCase().replace(/[^a-z0-9]+/g, "-");
}
