import type { APIRoute } from 'astro';
import { CALCULATORS } from '../config';
import { getAllNews, getAllGuides } from '../lib/content';

export const GET: APIRoute = () => {
  const items = [
    { type: 'Tracker', title: 'Global Orbital Launch Manifest (Launch Library 2)', url: '/launches/', excerpt: 'Upcoming and recently completed global orbital rocket launches across SpaceX, Rocket Lab, ULA, and CASC.' },
    { type: 'Tracker', title: 'Aerospace, Defense & Space Primes SEC 10-K Scoreboard', url: '/defense/', excerpt: 'Audited annual revenue, net income, margins, and operating cash flow across 12 defense and space primes.' },
    { type: 'Tracker', title: 'Live NORAD Space Stations & Orbital Ephemeris', url: '/satellites/', excerpt: 'Real-time CelesTrak NORAD GP altitude, inclination, velocity, and period for ISS, Tiangong, and visiting modules.' },
    ...CALCULATORS.map((c) => ({
      type: 'Calculator',
      title: c.title,
      url: `/calculators/${c.slug}/`,
      excerpt: c.description,
    })),
    ...getAllNews().map((n) => ({
      type: 'News',
      title: n.title,
      url: `/news/${n.slug}/`,
      excerpt: n.excerpt,
    })),
    ...getAllGuides().map((g) => ({
      type: 'Guide',
      title: g.title,
      url: `/guides/${g.slug}/`,
      excerpt: g.excerpt,
    })),
  ];

  return new Response(JSON.stringify(items), {
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
  });
};
