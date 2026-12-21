import {hasDeep} from '../lib/deep'
import { issuerNames, articleIssuers } from '../lib/storyIssuers.mjs'
import {directory,profilePaths} from '../lib/directory'
import { releases } from '../lib/releases';
import type { APIRoute } from 'astro';
import { CALCULATORS } from '../config';
import { getAllNews, getAllGuides } from '../lib/content';
import primesData from '../data/defense_primes.json';
import { LAUNCH_VEHICLES } from '../data/launch_vehicles';

export const GET: APIRoute = () => {
  const aliases = (ticker:string) => [ticker, ...issuerNames[ticker as keyof typeof issuerNames].split('|'), ...(ticker==='ECHO'?['SATS']:[])]
  const items = [
    {type:'Tracker',title:'Earnings calendar and reported results',url:'/defense/earnings/',excerpt:'Company announcements, fiscal periods, SEC filing dates and amendments.'},
    {type:'Database',title:'Aerospace and defense company directory',url:'/defense/companies/',
      keywords:directory.filter(e=>!hasDeep("defense",e.slug)).flatMap(e=>aliases(e.ticker)),
      excerpt:'Find quarterly results by SEC identifier or ticker, including EchoStar (formerly SATS). '+directory.filter(e=>!hasDeep("defense",e.slug)).map(e=>e.name+' ('+e.ticker+')').join(', ')},
    ...releases.map(d=>({type:'Tracker',title:d.year+' orbital launch comparison',url:'/launches/'+d.year+'/',excerpt:'Attempts and full success by provider, geography, site and vehicle.'})),
    {type:'Tracker',title:'Quarterly financials',url:'/defense/financials/',excerpt:'Revenue, operating margin, cash flow and outlook.'},
    {type:'Tracker',title:'Defense contract obligations',url:'/defense/contracts/',excerpt:'Signed prime obligations by recipient and service.'},
    { type: 'Tracker', title: 'Launch manifest (Launch Library 2)', url: '/launches/', excerpt: 'A dated sample of schedules, uncertain reports and outcomes.' },
    { type: 'Database', title: 'Orbital Launch Vehicle Spec & Economics Database', url: '/vehicles/', excerpt: 'Compare payload to LEO/GTO, vacuum Isp, $/kg launch cost, thrust, and reusability across 14 global orbital rockets.' },
    { type: 'Tracker', title: 'Aerospace, Defense & Space Primes SEC 10-K Scoreboard', url: '/defense/', excerpt: 'Audited annual revenue, net income, margins, and operating cash flow across 12 defense and space primes.' },
    { type: 'Tracker', title: 'NORAD Space Stations & Orbital Ephemeris', url: '/satellites/', excerpt: 'Dated CelesTrak NORAD GP altitude, inclination, velocity, and period for ISS, Tiangong, and visiting modules.' },
    ...LAUNCH_VEHICLES.filter(v=>hasDeep("vehicles",v.slug)).map((v) => ({
      type: 'Launch Vehicle',
      title: `${v.name} (${v.operator}) Specs & $/kg Economics`,
      url: `/vehicles/${v.slug}/`,
      excerpt: `${v.classTier} ${v.reusability}: ${v.payloadLeoKg.toLocaleString()} kg to LEO, modeled $${v.costPerKgLeo.toLocaleString()}/kg, ${v.stages[v.stages.length - 1]?.ispVacSec}s upper-stage Isp.`,
    })),
    ...primesData.companies.filter(c=>hasDeep("defense",c.ticker.toLowerCase())).map((c) => ({
      type: 'Defense Prime',
      title: `${c.name} (${c.ticker}) SEC 10-K Financials & Profile`,
      url: profilePaths[c.ticker],
      keywords: aliases(c.ticker),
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
      keywords: articleIssuers(n).flatMap(aliases),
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
