import type { APIRoute } from 'astro';
import { CALCULATORS } from '../config';
import { getAllNews, getAllGuides } from '../lib/content';
import primesData from '../data/defense_primes.json';
import { LAUNCH_VEHICLES } from '../data/launch_vehicles';

export const GET: APIRoute = () => {
  const items = [
    { type: 'Tracker', title: 'Global Orbital Launch Manifest (Launch Library 2)', url: '/launches/', excerpt: 'Upcoming and recently completed global orbital rocket launches across SpaceX, Rocket Lab, ULA, and CASC.' },
    { type: 'Database', title: 'Orbital Launch Vehicle Spec & Economics Database', url: '/vehicles/', excerpt: 'Compare payload to LEO/GTO, vacuum Isp, $/kg launch cost, thrust, and reusability across 14 global orbital rockets.' },
    { type: 'Tracker', title: 'Aerospace, Defense & Space Primes SEC 10-K Scoreboard', url: '/defense/', excerpt: 'Audited annual revenue, net income, margins, and operating cash flow across 12 defense and space primes.' },
    { type: 'Tracker', title: 'Live NORAD Space Stations & Orbital Ephemeris', url: '/satellites/', excerpt: 'Real-time CelesTrak NORAD GP altitude, inclination, velocity, and period for ISS, Tiangong, and visiting modules.' },
    ...LAUNCH_VEHICLES.map((v) => ({
      type: 'Launch Vehicle',
      title: `${v.name} (${v.operator}) Specs & $/kg Economics`,
      url: `/vehicles/${v.slug}/`,
      excerpt: `${v.classTier} ${v.reusability}: ${v.payloadLeoKg.toLocaleString()} kg to LEO, est. $${v.costPerKgLeo.toLocaleString()}/kg, ${v.stages[v.stages.length - 1]?.ispVacSec}s upper-stage Isp.`,
    })),
    ...primesData.companies.map((c) => ({
      type: 'Defense Prime',
      title: `${c.name} (${c.ticker}) SEC 10-K Financials & Profile`,
      url: `/defense/${c.ticker.toLowerCase()}/`,
      excerpt: `${c.segment}: $${c.revenueB.toFixed(2)}B revenue, ${c.netMarginPct.toFixed(1)}% net margin, $${c.operatingCashFlowB.toFixed(2)}B operating cash flow (FY ${c.fiscalYearEnd}).`,
    })),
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
