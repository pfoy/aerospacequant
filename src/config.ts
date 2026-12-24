export const SITE_NAME = 'AerospaceQuant';
export const SITE_URL = 'https://aerospacequant.com';
export const SITE_TAGLINE = 'Quantitative Space Launches, Orbital Telemetry & Defense Prime Intelligence';
export const SITE_DESCRIPTION =
  'Dated launch schedules and outcomes, CelesTrak NORAD space station telemetry, SEC EDGAR 10-K defense prime financials, and aerospace physics calculators.';
export const INDEXNOW_KEY = 'aq82c64d1f9b7e3a504c28f1d6e9a7b3';
export const EDITORIAL_EMAIL = 'editorial@aerospacequant.com';

export const NAV_LINKS = [
  { label: 'Launches', href: '/launches/' },
  { label: 'Vehicles', href: '/vehicles/' },
  { label: 'Companies', href: '/defense/companies/' },
  { label: 'Orbit Tracker', href: '/satellites/' },
  { label: 'Calculators', href: '/calculators/' },
  { label: 'News', href: '/news/' },
  { label: 'Guides', href: '/guides/' },
];

export const CALCULATORS = [
  {
    slug: 'rocket-delta-v',
    title: 'Tsiolkovsky Rocket Equation & Delta-V Calculator',
    shortTitle: 'Rocket Delta-V',
    category: 'Propulsion',
    description:
      'Calculate exact stage delta-v (m/s and km/s), propellant mass fraction, and orbital reach (LEO, GTO, TLI) from specific impulse and wet/dry mass.',
  },
  {
    slug: 'orbital-mechanics',
    title: 'Orbital Velocity, Period & Altitude Calculator',
    shortTitle: 'Orbital Mechanics',
    category: 'Astrodynamics',
    description:
      'Compute circular orbital speed, period in minutes, daily revolutions, and ground-horizon footprint across LEO, MEO, and GEO altitudes.',
  },
  {
    slug: 'mach-speed',
    title: 'Mach Number, ISA Altitude & Airspeed Calculator',
    shortTitle: 'Mach & Airspeed',
    category: 'Aerodynamics',
    description:
      'Convert Mach numbers at any flight level using the International Standard Atmosphere into knots, mph, km/h, and aerodynamic speed regime.',
  },
  {
    slug: 'launch-cost-per-kg',
    title: 'Orbital Payload Launch Cost ($/kg) Calculator',
    shortTitle: 'Launch Cost $/kg',
    category: 'Space Economics',
    description:
      'Benchmark rideshare vs. dedicated launch pricing across Falcon 9, Falcon Heavy, Electron, Vulcan, and Ariane 6 by payload mass and orbit.',
  },
  {
    slug: 'satellite-link-budget',
    title: 'Satellite Free-Space Path Loss & Latency Calculator',
    shortTitle: 'Sat Link & Latency',
    category: 'SatCom RF',
    description:
      'Compute RF Free-Space Path Loss (FSPL in dB) and speed-of-light one-way and round-trip latency across S, X, Ku, and Ka satellite bands.',
  },
  {
    slug: 'hohmann-transfer',
    title: 'Hohmann Transfer Orbit Delta-V & Flight Time Calculator',
    shortTitle: 'Hohmann Transfer',
    category: 'Astrodynamics',
    description:
      'Compute two-impulse Hohmann transfer Delta-V burns, semi-major axis, and transfer flight time between circular Earth orbits (LEO, ISS, MEO, GEO, TLI).',
  },
  {
    slug: 'thrust-to-weight',
    title: 'Rocket Thrust-to-Weight Ratio (TWR) & Acceleration Calculator',
    shortTitle: 'Rocket TWR',
    category: 'Propulsion',
    description:
      'Calculate sea-level or planetary liftoff Thrust-to-Weight Ratio, net upward acceleration, excess thrust margin, and propellant burn rate.',
  },
  {
    slug: 'radar-horizon',
    title: 'Radar Horizon Distance & RF Line-of-Sight Calculator',
    shortTitle: 'Radar Horizon',
    category: 'Defense RF',
    description:
      'Evaluate 4/3-Earth atmospheric RF radar horizon and geometric optical line-of-sight range for coastal stations, ships, and survey aircraft.',
  },
];
