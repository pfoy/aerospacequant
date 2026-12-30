import {getDeep,hasDeep} from '../lib/deep'
import {profilePaths} from '../lib/directory'
import { releases } from '../lib/releases';
import type { APIRoute } from 'astro';
import { SITE_URL, CALCULATORS } from '../config';
import { getAllNews, getAllGuides } from '../lib/content';
import primesData from '../data/defense_primes.json';
import { LAUNCH_VEHICLES } from '../data/launch_vehicles';
import archiveData from '../data/launch_archive.json';
import aircraftData from '../data/military_aircraft.json';
import compData from '../data/aerospace_companies.json';

export const GET: APIRoute = () => {
  const today = new Date().toISOString().slice(0, 10);
  const primesMod = primesData.fetchedAt.slice(0, 10);
  const staticUrls = [
    '/',
    '/launches/',
    ...releases.map(d=>'/launches/'+d.year+'/'),
    '/spaceports/',
    '/providers/',
    '/starship/',
    '/artemis/',
    '/vehicles/',
    '/defense/',
    '/defense/companies/',
    '/defense/earnings/',
    '/defense/contracts/',
    '/defense/financials/',
    '/military-aircraft/',
    '/defense-budgets/',
    '/companies/',
    '/salaries/',
    '/satellites/',
    '/iss/',
    '/asteroids/',
    '/calculators/',
    '/news/',
    '/guides/',
    '/about/',
    '/methodology/',
    '/editorial-policy/',
    '/contact/',
    '/privacy/',
    '/terms/',
    '/search/',
  ];

  const entries = [
    ...staticUrls.map((p) => ({ path: p, lastmod: today })),
    ...archiveData.spaceports.map((sp) => ({
      path: `/spaceports/${sp.slug}/`,
      lastmod: today,
    })),
    ...archiveData.providers.map((pr) => ({
      path: `/providers/${pr.slug}/`,
      lastmod: today,
    })),
    ...aircraftData.systems.map((s) => ({
      path: `/military-aircraft/${s.slug}/`,
      lastmod: today,
    })),
    ...compData.companies.filter((c) => !c.hasSecProfile).map((c) => ({
      path: `/companies/${c.slug}/`,
      lastmod: today,
    })),
    ...LAUNCH_VEHICLES.filter(v=>hasDeep("vehicles",v.slug)).map((v) => ({
      path: `/vehicles/${v.slug}/`,
      lastmod: getDeep("vehicles",v.slug)!.updated,
    })),
    ...primesData.companies.filter(c=>hasDeep("defense",c.ticker.toLowerCase())).map((c) => ({
      path: profilePaths[c.ticker],
      lastmod: [primesMod,getDeep("defense",c.ticker.toLowerCase())!.updated].sort()[1],
    })),
    ...CALCULATORS.map((c) => ({ path: `/calculators/${c.slug}/`, lastmod: today })),
    ...getAllNews().map((n) => ({ path: `/news/${n.slug}/`, lastmod: n.publishedAt.slice(0, 10) })),
    ...getAllGuides().map((g) => ({ path: `/guides/${g.slug}/`, lastmod: g.updatedAt.slice(0, 10) })),
  ];

  const xml = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${entries
  .map((e) => `  <url><loc>${SITE_URL}${e.path}</loc><lastmod>${e.lastmod}</lastmod></url>`)
  .join('\n')}
</urlset>`;

  return new Response(xml, { headers: { 'Content-Type': 'application/xml; charset=utf-8' } });
};
