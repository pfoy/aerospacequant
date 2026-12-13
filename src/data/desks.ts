// The fixed newsroom desks. Every news story's `category` must be exactly one of these titles
// (pipeline/news_qa.py reads this file; pipeline/WRITER_BRIEF.md lists the same five).
// The homepage renders one section per desk (src/components/DeskSections.astro).
export interface NewsDesk {
  title: string; // = story category
  link: string;
  linkLabel: string;
  max: number;
  prefer: 'feature' | 'mirror' | 'split' | 'rows' | 'grid' | 'band';
  note?: string;
}

export const NEWS_DESKS: NewsDesk[] = [
  { title: 'Launch & Exploration', link: '/launches/', linkLabel: 'Global launch manifest', max: 6, prefer: 'feature' },
  { title: 'Defense Programs & Contracts', link: '/news/', linkLabel: 'All stories', max: 6, prefer: 'split' },
  { title: 'Satellites & Orbital Ops', link: '/satellites/', linkLabel: 'Live NORAD tracker', max: 3, prefer: 'band', note: 'CelesTrak NORAD telemetry' },
  { title: 'Space Business & Policy', link: '/guides/', linkLabel: 'Space economy guides', max: 6, prefer: 'mirror' },
  { title: 'Defense Primes & Earnings', link: '/defense/', linkLabel: 'SEC 10-K scoreboard', max: 6, prefer: 'grid' },
];

export const NEWS_CATEGORIES = NEWS_DESKS.map((d) => d.title);
