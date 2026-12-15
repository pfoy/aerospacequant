import { releases } from '../lib/releases';
import type { APIRoute } from 'astro';
import { SITE_URL, CALCULATORS } from '../config';
import { getAllNews, getAllGuides } from '../lib/content';
import primesData from '../data/defense_primes.json';
import { LAUNCH_VEHICLES } from '../data/launch_vehicles';
import { reviewedCompany } from '../lib/companyReview';
import { hasDeep } from '../lib/deep';

export const GET: APIRoute = () => {
  const today = new Date().toISOString().slice(0, 10);
  const primesMod = primesData.fetchedAt.slice(0, 10);
  const staticUrls = [
    '/',
    '/launches/',
    ...releases.map(d=>'/launches/'+d.year+'/'),
    '/vehicles/',
    '/defense/',
    '/defense/contracts/',
    '/defense/financials/',
    '/satellites/',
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
    // Vehicle and prime pages are listed only once rewritten (deep file); thin ones are noindex.
    ...LAUNCH_VEHICLES.filter((v) => hasDeep('vehicles', v.slug)).map((v) => ({
      path: `/vehicles/${v.slug}/`,
      lastmod: today,
    })),
    ...primesData.companies.filter((c) => hasDeep('defense', c.ticker.toLowerCase()) || reviewedCompany(c)).map((c) => ({
      path: `/defense/${c.ticker.toLowerCase()}/`,
      lastmod: primesMod,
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
