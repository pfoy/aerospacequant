import newsItems from '../data/news.json';
import guideItems from '../data/guides.json';
import type { ChartSpec, FigureSpec, EmbedSpec, QuoteSpec, TableSpec, AgendaItem } from './exhibitTypes';

/** An in-story visual, rendered after body paragraph `after` (0-based; -1 = before the first paragraph). */
export interface StoryExhibitSpec {
  after: number;
  figure?: FigureSpec;
  embed?: EmbedSpec;
  quote?: QuoteSpec;
  chart?: ChartSpec;
  table?: TableSpec;
  agenda?: { title?: string; items: AgendaItem[] };
}

export interface NewsArticle {
  slug: string;
  title: string;
  category: string;
  publishedAt: string;
  updatedAt?: string;
  readTime: string;
  author: string;
  image: string;
  imageAlt: string;
  /** Cover credit, e.g. "NASA/Joel Kowsky" (required for any cover not made by AerospaceQuant). */
  imageCredit?: string;
  imageCreditUrl?: string;
  excerpt: string;
  keyTakeaways: string[];
  body: string[];
  exhibits?: StoryExhibitSpec[];
  sources: { label: string; url: string }[];
}

export interface GuideArticle {
  slug: string;
  title: string;
  category: string;
  updatedAt: string;
  readTime: string;
  image: string;
  imageAlt: string;
  imageCredit?: string;
  imageCreditUrl?: string;
  excerpt: string;
  worksheet?: {columns:string[]; rows:string[][]; links:{label:string;href:string}[]};
  keyFacts: { label: string; value: string }[];
  sections: { heading: string; paragraphs: string[] }[];
}

export function getAllNews(): NewsArticle[] {
  return [...(newsItems as NewsArticle[])].sort((a, b) =>
    b.publishedAt.localeCompare(a.publishedAt)
  );
}

export function getAllGuides(): GuideArticle[] {
  return [...(guideItems as GuideArticle[])];
}

export function formatShortDate(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    timeZone: 'UTC',
  });
}
