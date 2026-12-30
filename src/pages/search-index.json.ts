import {hasDeep} from '../lib/deep'
import { issuerNames, articleIssuers } from '../lib/storyIssuers.mjs'
import {directory,profilePaths} from '../lib/directory'
import { releases } from '../lib/releases';
import type { APIRoute } from 'astro';
import { CALCULATORS } from '../config';
import { getAllNews, getAllGuides } from '../lib/content';
import primesData from '../data/defense_primes.json';
import { LAUNCH_VEHICLES } from '../data/launch_vehicles';
import archiveData from '../data/launch_archive.json';
import aircraftData from '../data/military_aircraft.json';
import compData from '../data/aerospace_companies.json';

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
    { type: 'Directory', title: 'World Orbital Spaceports Directory (15 Major Ports)', url: '/spaceports/', excerpt: 'Live launch schedules, active pads, and 2024-2026 orbital launch cadence across 15 global spaceports.' },
    { type: 'Directory', title: 'Orbital Launch Provider Hubs (SpaceX, Rocket Lab, Blue Origin, ULA)', url: '/providers/', excerpt: '2024-2026 orbital launch counts, success rates, rocket fleets, and upcoming manifests.' },
    { type: 'Tracker', title: 'SpaceX Starship Mission Tracker & Flight Log', url: '/starship/', excerpt: 'Complete Launch Library 2 Starship / Super Heavy flight history, outcomes, and upcoming missions.' },
    { type: 'Tracker', title: 'NASA Artemis Lunar Program Mission Tracker', url: '/artemis/', excerpt: 'Live SLS, Orion, Gateway, and Starship HLS lunar landing schedule from Launch Library 2.' },
    ...archiveData.spaceports.map((sp) => ({
      type: 'Spaceport',
      title: `${sp.name} Launch Schedule & 2024-2026 Archive`,
      url: `/spaceports/${sp.slug}/`,
      excerpt: `${sp.region}: ${sp.archive2024_2026.attempts} orbital flights (2024-2026, ${sp.archive2024_2026.successRatePct}% success), ${sp.upcomingCount} upcoming, +${sp.earthRotationBoostMs} m/s east boost.`,
    })),
    ...archiveData.providers.map((pr) => ({
      type: 'Provider',
      title: `${pr.name} Launch Schedule & Rocket Fleet`,
      url: `/providers/${pr.slug}/`,
      excerpt: `${pr.fullName}: ${pr.archive2024_2026.attempts} orbital flights (2024-2026, ${pr.archive2024_2026.successRatePct}% success), ${pr.upcomingCount} upcoming.`,
    })),
    { type: 'Database', title: 'Orbital Launch Vehicle Spec & Economics Database', url: '/vehicles/', excerpt: 'Compare payload to LEO/GTO, vacuum Isp, $/kg launch cost, thrust, and reusability across 14 global orbital rockets.' },
    { type: 'Tracker', title: 'Aerospace, Defense & Space Primes SEC 10-K Scoreboard', url: '/defense/', excerpt: 'Audited annual revenue, net income, margins, and operating cash flow across 12 defense and space primes.' },
    { type: 'Database', title: 'Military Aircraft, Drones & Missile Systems Database (Top 60)', url: '/military-aircraft/', excerpt: 'Unit cost, active fleet counts, prime contractors, range, and speed across 60 U.S. and allied fighters, bombers, drones, and missiles.' },
    { type: 'Tracker', title: 'Global Defense Budgets (Top 50 Countries) & U.S. DoD FY2020-FY2027', url: '/defense-budgets/', excerpt: 'Top 50 nations by military spending, NATO 2% GDP compliance, U.S. DoD budget by branch, and global aircraft carrier fleets.' },
    { type: 'Directory', title: 'Global Aerospace, Defense, Space, Drone & eVTOL Companies (65 Leaders)', url: '/companies/', excerpt: '65 public and private aerospace leaders spanning SpaceX, Blue Origin, Anduril, Shield AI, Joby, Archer, and defense primes.' },
    { type: 'Tracker', title: '50-State Aerospace Engineer & Avionics Technician Salaries (BLS OEWS)', url: '/salaries/', excerpt: 'Median, mean, and 90th-percentile aerospace engineer (SOC 17-2011) and avionics tech pay across all 50 states.' },
    ...compData.companies.filter((c) => !c.hasSecProfile).map((c) => ({
      type: 'Company',
      title: `${c.name} (${c.category}) Intelligence Profile`,
      url: `/companies/${c.slug}/`,
      excerpt: `${c.ownership} (${c.country}): ${c.revOrValLabel}. Flagship: ${c.flagship}.`,
    })),
    ...aircraftData.systems.map((s) => ({
      type: 'Military System',
      title: `${s.name} (${s.category}) Specs & Unit Cost`,
      url: `/military-aircraft/${s.slug}/`,
      excerpt: `${s.role} by ${s.primeContractor}: $${s.unitCostM < 1 ? Math.round(s.unitCostM * 1000) + 'k' : s.unitCostM.toFixed(1) + 'M'} unit cost, ${s.activeFleetCount.toLocaleString()} active, ${s.rangeKm.toLocaleString()} km range.`,
    })),
    { type: 'Tracker', title: 'Live Satellite Constellations & NORAD Space Stations', url: '/satellites/', excerpt: 'CelesTrak NORAD GP active satellite counts and altitude shells across Starlink, OneWeb, Kuiper, Planet, Iridium, GPS, Galileo, GLONASS, and stations.' },
    { type: 'Tracker', title: 'International Space Station (ISS) Live Telemetry & Humans in Space', url: '/iss/', excerpt: 'Live NORAD 25544 ISS altitude, speed, inclination, Tiangong comparison, and current roster of humans in orbit.' },
    { type: 'Tracker', title: 'NASA JPL Near-Earth Asteroid Close-Approach Tracker', url: '/asteroids/', excerpt: 'Live 60-day NASA JPL CNEOS catalog of Near-Earth Objects passing within 0.05 AU (Lunar Distances, km, velocity, diameter).' },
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
