// Deep (rewritten) evergreen content: one JSON file per page at src/data/deep/<section>/<slug>.json.
// A vehicle or defense-prime page WITHOUT a deep file is thin (under ~250 words unique to it), so it renders
// `noindex, follow` and stays out of the sitemap. Adding the deep file re-indexes it automatically.
// Schema and rules: pipeline/evergreen/DEEP_BRIEF.md; validator: pipeline/evergreen/check_deep.py.
export interface DeepEntry {
  slug: string;
  updated: string; // YYYY-MM-DD, shown as "Last reviewed"
  title?: string; // optional <title> override
  metaDescription?: string;
  sections: { h: string; paras: string[]; table?: { headers: string[]; rows: string[][] } }[];
  faqs?: { q: string; a: string }[];
  sources: { title: string; url: string; publisher?: string }[];
}

export type DeepSection = 'vehicles' | 'defense';

const files = import.meta.glob<{ default: DeepEntry }>('../data/deep/*/*.json', { eager: true });

export function getDeep(section: DeepSection, slug: string): DeepEntry | undefined {
  return files[`../data/deep/${section}/${slug}.json`]?.default;
}

export function hasDeep(section: DeepSection, slug: string): boolean {
  return Boolean(getDeep(section, slug));
}
