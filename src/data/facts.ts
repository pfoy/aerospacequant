import primesData from './defense_primes.json';

export interface PrimaryFact<T = number | string> {
  value: T;
  unit: string;
  label: string;
  sourceName: string;
  sourceUrl: string;
  verifiedAt: string;
}

/**
 * Centralized primary-source physical, atmospheric, RF, and financial constants.
 * Every constant cites an official standards body (.gov, NIST, NGA, ICAO, ITU, IEEE, SEC).
 */
export const PHYSICAL_FACTS = {
  STANDARD_GRAVITY_MS2: {
    value: 9.80665,
    unit: 'm/s^2',
    label: 'Standard Acceleration of Gravity (g0)',
    sourceName: 'NIST CODATA 2022 Fundamental Physical Constants',
    sourceUrl: 'https://physics.nist.gov/cgi-bin/cuu/Value?gn',
    verifiedAt: '2026-12-12',
  },
  SPEED_OF_LIGHT_KMS: {
    value: 299792.458,
    unit: 'km/s',
    label: 'Speed of Light in Vacuum (c)',
    sourceName: 'NIST CODATA 2022 (Exact SI Definition)',
    sourceUrl: 'https://physics.nist.gov/cgi-bin/cuu/Value?c',
    verifiedAt: '2026-12-12',
  },
  EARTH_MU_KM3S2: {
    value: 398600.4418,
    unit: 'km^3/s^2',
    label: 'Earth Standard Gravitational Parameter (GM)',
    sourceName: 'NGA WGS 84 (NGA.STND.0036_1.0.0_WGS84)',
    sourceUrl: 'https://earth-info.nga.mil/',
    verifiedAt: '2026-12-12',
  },
  EARTH_EQUATORIAL_RADIUS_KM: {
    value: 6378.137,
    unit: 'km',
    label: 'Earth Equatorial Semi-Major Axis (a)',
    sourceName: 'NGA WGS 84 (NGA.STND.0036_1.0.0_WGS84)',
    sourceUrl: 'https://earth-info.nga.mil/',
    verifiedAt: '2026-12-12',
  },
  EARTH_MEAN_RADIUS_KM: {
    value: 6371.0088,
    unit: 'km',
    label: 'Earth Mean Volumetric Radius',
    sourceName: 'IUGG / NASA Earth Fact Sheet',
    sourceUrl: 'https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html',
    verifiedAt: '2026-12-12',
  },
  EARTH_SIDEREAL_DAY_SEC: {
    value: 86164.0905,
    unit: 'seconds',
    label: 'Earth Sidereal Rotation Period (GEO Period)',
    sourceName: 'IERS Conventions / NASA Earth Fact Sheet',
    sourceUrl: 'https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html',
    verifiedAt: '2026-12-12',
  },
  GEO_ALTITUDE_KM: {
    value: 35786,
    unit: 'km',
    label: 'Geostationary Orbit Altitude Above Equator',
    sourceName: 'NASA Earth Observatory / WGS 84 Derived',
    sourceUrl: 'https://earthobservatory.nasa.gov/features/OrbitsCatalog',
    verifiedAt: '2026-12-12',
  },
  ISA_SEA_LEVEL_TEMP_K: {
    value: 288.15,
    unit: 'K',
    label: 'ISA Sea-Level Standard Temperature (15.0 C)',
    sourceName: 'ICAO Doc 7488/3 Manual of the ICAO Standard Atmosphere',
    sourceUrl: 'https://www.icao.int/',
    verifiedAt: '2026-12-12',
  },
  ISA_TROPOSPHERE_LAPSE_KM: {
    value: 0.0065,
    unit: 'K/m',
    label: 'ISA Troposphere Temperature Lapse Rate (0 to 11,000 m)',
    sourceName: 'ICAO Doc 7488/3 Manual of the ICAO Standard Atmosphere',
    sourceUrl: 'https://www.icao.int/',
    verifiedAt: '2026-12-12',
  },
  ISA_TROPOPAUSE_TEMP_K: {
    value: 216.65,
    unit: 'K',
    label: 'ISA Lower Stratosphere Isothermal Temp (-56.5 C, 11 to 20 km)',
    sourceName: 'ICAO Doc 7488/3 Manual of the ICAO Standard Atmosphere',
    sourceUrl: 'https://www.icao.int/',
    verifiedAt: '2026-12-12',
  },
  DRY_AIR_GAS_CONSTANT: {
    value: 287.05287,
    unit: 'J/(kg*K)',
    label: 'Specific Gas Constant for Dry Air (R)',
    sourceName: 'ICAO Doc 7488/3 / ISO 2533:1975',
    sourceUrl: 'https://www.iso.org/standard/7472.html',
    verifiedAt: '2026-12-12',
  },
  DRY_AIR_GAMMA: {
    value: 1.4,
    unit: 'dimensionless',
    label: 'Ratio of Specific Heats for Dry Air (gamma)',
    sourceName: 'NASA Glenn Research Center / ISO 2533:1975',
    sourceUrl: 'https://www.grc.nasa.gov/www/k-12/airplane/sound.html',
    verifiedAt: '2026-12-12',
  },
  FSPL_CONSTANT_KM_GHZ: {
    value: 92.4478,
    unit: 'dB',
    label: 'Free-Space Path Loss Constant (d in km, f in GHz)',
    sourceName: 'ITU-R Recommendation P.525-4',
    sourceUrl: 'https://www.itu.int/rec/R-REC-P.525/en',
    verifiedAt: '2026-12-12',
  },
  RADAR_EFFECTIVE_EARTH_RADIUS_KM: {
    value: 8494.8,
    unit: 'km',
    label: '4/3 Effective Earth Radius for Standard Tropospheric RF Refraction',
    sourceName: 'ITU-R P.834-9 / FAA Radar Engineering Standards',
    sourceUrl: 'https://www.itu.int/rec/R-REC-P.834/en',
    verifiedAt: '2026-12-12',
  },
} as const satisfies Record<string, PrimaryFact>;

/**
 * Live SEC EDGAR XBRL Form 10-K derived sector aggregates.
 * Computed directly from src/data/defense_primes.json so copy never drifts from audited filings.
 */
const topProfitCompany = [...primesData.companies].sort((a, b) => b.netIncomeB - a.netIncomeB)[0];
const topMarginCompany = [...primesData.companies].sort((a, b) => b.netMarginPct - a.netMarginPct)[0];

export const SEC_PRIMES_SUMMARY = {
  fetchedAt: primesData.fetchedAt,
  sourceName: primesData.source,
  sourceUrl: 'https://www.sec.gov/edgar/searchedgar/companysearch',
  companyCount: primesData.companyCount,
  combinedRevenueB: primesData.combinedRevenueB,
  combinedNetIncomeB: primesData.combinedNetIncomeB,
  topProfitCompany,
  topMarginCompany,
};
