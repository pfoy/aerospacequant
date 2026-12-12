export interface VehicleStage {
  stage: string;
  engines: string;
  propellant: string;
  thrustKN: string;
  ispVacSec: number;
}

export interface LaunchVehicle {
  slug: string;
  name: string;
  operator: string;
  country: string;
  status: 'Active' | 'In Development';
  classTier: 'Small-Lift' | 'Medium-Lift' | 'Heavy-Lift' | 'Super Heavy-Lift';
  reusability: 'Fully Reusable' | 'First-Stage Reusable' | 'Expendable';
  firstFlightYear: number;
  heightM: number;
  diameterM: number;
  liftoffMassTons: number;
  liftoffThrustKN: number;
  payloadLeoKg: number;
  payloadGtoKg: number | null;
  payloadSsoKg: number | null;
  fairingDiameterM: number;
  estPriceM: number;
  costPerKgLeo: number;
  reliabilityRating: string;
  reliabilityDetail: string;
  launchSites: string[];
  summary: string;
  economicsAnalysis: string;
  technicalHighlights: string[];
  stages: VehicleStage[];
  relatedPrime?: { ticker: string; name: string; role: string };
}

export const LAUNCH_VEHICLES: LaunchVehicle[] = [
  {
    slug: 'falcon-9',
    name: 'Falcon 9 Block 5',
    operator: 'SpaceX',
    country: 'United States',
    status: 'Active',
    classTier: 'Medium-Lift',
    reusability: 'First-Stage Reusable',
    firstFlightYear: 2010,
    heightM: 70.0,
    diameterM: 3.7,
    liftoffMassTons: 549,
    liftoffThrustKN: 7607,
    payloadLeoKg: 17500,
    payloadGtoKg: 5500,
    payloadSsoKg: 13500,
    fairingDiameterM: 5.2,
    estPriceM: 69.75,
    costPerKgLeo: 3986,
    reliabilityRating: '99%+ Operational Success',
    reliabilityDetail:
      'Over 400 orbital missions flown with the highest launch cadence in spaceflight history; boosters regularly exceed 20+ orbital flights with autonomous droneship and RTLS landings.',
    launchSites: ['LC-39A Kennedy Space Center', 'SLC-40 Cape Canaveral', 'SLC-4E Vandenberg SFB'],
    summary:
      'Falcon 9 Block 5 is the global benchmark for reusable medium-lift orbital launch, carrying the majority of commercial, Starlink, NASA crew/cargo, and U.S. national security payloads to orbit.',
    economicsAnalysis:
      'Commercial list pricing sits near $69.75M for a dedicated reusable flight (~$3,986/kg at reusable LEO capacity, or ~$3,060/kg expendable at 22,800 kg). SpaceX internal marginal flight cost is estimated significantly lower due to booster and fairing reuse, enabling $6,000-$6,500/kg Transporter and Bandwagon rideshare pricing that dominates smallsat access.',
    technicalHighlights: [
      'Nine sea-level Merlin 1D kerolox engines on the first stage using densified subcooled LOX and RP-1 for higher propellant density.',
      'Autonomous propulsive landing on offshore droneships (ASDS) or Return-to-Launch-Site (RTLS) pads plus ocean fairing recovery.',
      'Human-rated for NASA Commercial Crew Dragon missions and certified for NSSL Category C national security launches.',
    ],
    stages: [
      { stage: 'Stage 1 (Booster)', engines: '9x Merlin 1D', propellant: 'RP-1 / Subcooled LOX', thrustKN: '7,607 kN (SL)', ispVacSec: 311 },
      { stage: 'Stage 2 (Upper)', engines: '1x Merlin 1D Vacuum', propellant: 'RP-1 / Subcooled LOX', thrustKN: '981 kN (Vac)', ispVacSec: 348 },
    ],
  },
  {
    slug: 'falcon-heavy',
    name: 'Falcon Heavy',
    operator: 'SpaceX',
    country: 'United States',
    status: 'Active',
    classTier: 'Super Heavy-Lift',
    reusability: 'First-Stage Reusable',
    firstFlightYear: 2018,
    heightM: 70.0,
    diameterM: 12.2,
    liftoffMassTons: 1420,
    liftoffThrustKN: 22819,
    payloadLeoKg: 63800,
    payloadGtoKg: 26700,
    payloadSsoKg: 38000,
    fairingDiameterM: 5.2,
    estPriceM: 97.0,
    costPerKgLeo: 1520,
    reliabilityRating: '100% Mission Success',
    reliabilityDetail:
      'Perfect orbital mission success rate across commercial GEO satellites, U.S. Space Force direct-GEO missions, and NASA deep-space planetary probes (Psyche, Europa Clipper).',
    launchSites: ['LC-39A Kennedy Space Center'],
    summary:
      'Falcon Heavy pairs a strengthened Falcon 9 center core with two reusable side boosters and 27 Merlin 1D engines, delivering high-energy direct-GEO and interplanetary injection at a fraction of legacy heavy-lift pricing.',
    economicsAnalysis:
      'At $97M for a partially reusable configuration (side boosters recovered) and roughly $150M fully expendable, Falcon Heavy offers ~$1,520/kg theoretical expendable LEO cost and unmatched dollar-per-kilogram economics for direct-GEO and C3 > 0 interplanetary trajectories.',
    technicalHighlights: [
      '27 Merlin 1D engines generate 22.8 MN of liftoff thrust, enabling simultaneous twin side-booster landings at Cape Canaveral LZ-1 and LZ-2.',
      'Capable of direct geosynchronous orbit (GEO) insertion and high-C3 outer-planet escape trajectories (Jupiter, asteroid belt).',
      'Shares avionics, tooling, pad infrastructure, and upper-stage hardware directly with high-cadence Falcon 9 production.',
    ],
    stages: [
      { stage: 'Side Boosters (2x)', engines: '18x Merlin 1D', propellant: 'RP-1 / Subcooled LOX', thrustKN: '15,214 kN (SL)', ispVacSec: 311 },
      { stage: 'Center Core', engines: '9x Merlin 1D', propellant: 'RP-1 / Subcooled LOX', thrustKN: '7,607 kN (SL)', ispVacSec: 311 },
      { stage: 'Stage 2 (Upper)', engines: '1x Merlin 1D Vacuum', propellant: 'RP-1 / Subcooled LOX', thrustKN: '981 kN (Vac)', ispVacSec: 348 },
    ],
  },
  {
    slug: 'starship',
    name: 'Starship / Super Heavy',
    operator: 'SpaceX',
    country: 'United States',
    status: 'In Development',
    classTier: 'Super Heavy-Lift',
    reusability: 'Fully Reusable',
    firstFlightYear: 2023,
    heightM: 121.3,
    diameterM: 9.0,
    liftoffMassTons: 5000,
    liftoffThrustKN: 74400,
    payloadLeoKg: 100000,
    payloadGtoKg: 21000,
    payloadSsoKg: 85000,
    fairingDiameterM: 9.0,
    estPriceM: 100.0,
    costPerKgLeo: 1000,
    reliabilityRating: 'Iterative Flight Test Campaign',
    reliabilityDetail:
      'Rapid integrated flight test program demonstrating Super Heavy Mechazilla tower catch, hot-staging separation, and orbital-velocity Ship reentry; commercial full-reuse cadence ramping.',
    launchSites: ['Starbase Boca Chica, Texas', 'LC-39A Kennedy Space Center (under construction)'],
    summary:
      'Starship / Super Heavy is the largest and most powerful launch system ever flown, engineered for complete and rapid two-stage reusability using stainless-steel structures and full-flow staged-combustion Raptor methalox engines.',
    economicsAnalysis:
      'At an early commercial target of ~$100M for 100+ metric tons to LEO ($1,000/kg) and long-term marginal reuse targets well under $200/kg, Starship is designed to step-change orbital logistics, Starlink V3 deployment, orbital propellant depots, and Artemis lunar landers.',
    technicalHighlights: [
      '33 Raptor methalox engines on Super Heavy deliver ~74.4 MN of thrust with hot-staging interstage separation.',
      'Both Super Heavy booster and Starship upper stage are designed for tower-arm (Mechazilla) catch and rapid turnaround.',
      'In-orbit cryogenic methane/LOX refueling architecture unlocks 100-ton payload delivery to the lunar surface (Artemis HLS) and Mars.',
    ],
    stages: [
      { stage: 'Super Heavy Booster', engines: '33x Raptor (Full-Flow Staged)', propellant: 'Liquid Methane / LOX', thrustKN: '74,400 kN (SL)', ispVacSec: 350 },
      { stage: 'Starship Upper Stage', engines: '3x Raptor SL + 3x Raptor Vac', propellant: 'Liquid Methane / LOX', thrustKN: '14,700 kN (Vac)', ispVacSec: 380 },
    ],
  },
  {
    slug: 'electron',
    name: 'Electron',
    operator: 'Rocket Lab USA',
    country: 'United States / New Zealand',
    status: 'Active',
    classTier: 'Small-Lift',
    reusability: 'First-Stage Reusable',
    firstFlightYear: 2017,
    heightM: 18.0,
    diameterM: 1.2,
    liftoffMassTons: 13.0,
    liftoffThrustKN: 224,
    payloadLeoKg: 300,
    payloadGtoKg: null,
    payloadSsoKg: 200,
    fairingDiameterM: 1.2,
    estPriceM: 8.4,
    costPerKgLeo: 28000,
    reliabilityRating: '94%+ Operational Success',
    reliabilityDetail:
      'Over 55 orbital flights completed, making Electron the second most frequently launched U.S. rocket and the clear global leader in dedicated small-satellite launch.',
    launchSites: ['LC-1 Mahia Peninsula, New Zealand', 'LC-2 Wallops Island, Virginia'],
    summary:
      'Electron is a carbon-composite small-lift launch vehicle offering dedicated, on-demand orbital deployment for smallsats, Earth-observation constellations, and HASTE hypersonic defense test flights.',
    economicsAnalysis:
      'At an average selling price near $8.4M per dedicated mission (~$28,000/kg to LEO), Electron commands a premium over Falcon 9 rideshare because customers control exact launch timing, orbital inclination, altitude, and kick-stage phasing without waiting on primary-payload schedules.',
    technicalHighlights: [
      'Powered by 3D-printed, electric-turbopump-fed Rutherford kerolox engines driven by brushless DC motors and lithium-polymer batteries.',
      'Integrated Curie-powered Kick Stage enables precision multi-orbit circularization, debris-free deorbiting, and lunar/Venus transfer trajectories.',
      'HASTE variant launches suborbital hypersonic test payloads for the U.S. Department of Defense from Wallops Island.',
    ],
    stages: [
      { stage: 'Stage 1', engines: '9x Rutherford (Electric Pump)', propellant: 'RP-1 / LOX', thrustKN: '224 kN (SL)', ispVacSec: 311 },
      { stage: 'Stage 2', engines: '1x Rutherford Vacuum', propellant: 'RP-1 / LOX', thrustKN: '25.8 kN (Vac)', ispVacSec: 343 },
      { stage: 'Kick Stage', engines: '1x Curie', propellant: 'Monopropellant / Hypergolic', thrustKN: '0.12 kN (Vac)', ispVacSec: 300 },
    ],
    relatedPrime: { ticker: 'RKLB', name: 'Rocket Lab USA', role: 'Prime designer, manufacturer, and operator of Electron and HASTE.' },
  },
  {
    slug: 'neutron',
    name: 'Neutron',
    operator: 'Rocket Lab USA',
    country: 'United States',
    status: 'In Development',
    classTier: 'Medium-Lift',
    reusability: 'First-Stage Reusable',
    firstFlightYear: 2026,
    heightM: 43.0,
    diameterM: 7.0,
    liftoffMassTons: 480,
    liftoffThrustKN: 6800,
    payloadLeoKg: 13000,
    payloadGtoKg: 1500,
    payloadSsoKg: 10000,
    fairingDiameterM: 5.0,
    estPriceM: 55.0,
    costPerKgLeo: 4231,
    reliabilityRating: 'Pre-Maiden Flight Qualification',
    reliabilityDetail:
      'Archimedes engine hot-fire campaigns and LC-3 Wallops pad infrastructure nearing flight readiness; selected for U.S. Space Force NSSL Lane 1 onboarding.',
    launchSites: ['LC-3 Wallops Island, Virginia'],
    summary:
      'Neutron is Rocket Lab carbon-composite, reusable medium-lift launch vehicle designed specifically as a direct commercial and NSSL competitor to Falcon 9 for constellation deployment and deep-space missions.',
    economicsAnalysis:
      'Targeting ~$50M-$55M per launch (~$4,231/kg reusable to LEO, 15,000 kg expendable), Neutron eliminates fairing recovery costs via its integrated "Hungry Hippo" clamshell fairing that stays attached to the returning first stage.',
    technicalHighlights: [
      'Nine oxygen-rich staged-combustion Archimedes methalox engines on Stage 1 engineered for high reuse margin rather than peak chamber pressure.',
      'Integrated captive fairing ("Hungry Hippo") opens in flight to release the lightweight hung second stage, then closes for booster reentry.',
      'Automated fiber-placed carbon-composite tanks and structure reduce dry mass and simplify rapid RTLS recovery.',
    ],
    stages: [
      { stage: 'Stage 1 (Booster)', engines: '9x Archimedes (ORSC)', propellant: 'Liquid Methane / LOX', thrustKN: '6,800 kN (SL)', ispVacSec: 329 },
      { stage: 'Stage 2 (Hung Upper)', engines: '1x Archimedes Vacuum', propellant: 'Liquid Methane / LOX', thrustKN: '1,110 kN (Vac)', ispVacSec: 367 },
    ],
    relatedPrime: { ticker: 'RKLB', name: 'Rocket Lab USA', role: 'Prime developer funding Neutron and Archimedes R&D in SEC 10-K filings.' },
  },
  {
    slug: 'new-glenn',
    name: 'New Glenn',
    operator: 'Blue Origin',
    country: 'United States',
    status: 'Active',
    classTier: 'Heavy-Lift',
    reusability: 'First-Stage Reusable',
    firstFlightYear: 2025,
    heightM: 98.0,
    diameterM: 7.0,
    liftoffMassTons: 1300,
    liftoffThrustKN: 17100,
    payloadLeoKg: 45000,
    payloadGtoKg: 13000,
    payloadSsoKg: 35000,
    fairingDiameterM: 7.0,
    estPriceM: 110.0,
    costPerKgLeo: 2444,
    reliabilityRating: 'Early Operational Ramp',
    reliabilityDetail:
      'Achieved orbit on its inaugural NG-1 flight in January 2025; actively scaling booster recovery cadence on the Jacklyn landing platform for Amazon Kuiper, NASA, and NSSL.',
    launchSites: ['LC-36 Cape Canaveral Space Force Station'],
    summary:
      'New Glenn is Blue Origin heavy-lift reusable orbital rocket featuring a massive 7-meter payload fairing, seven BE-4 methalox booster engines, and a high-Isp BE-3U hydrolox upper stage.',
    economicsAnalysis:
      'With 45 metric tons to LEO and an estimated commercial price near $110M (~$2,444/kg), New Glenn targets high-volume megaconstellation batches (Project Kuiper), large national security satellites, and Blue Moon lunar landers.',
    technicalHighlights: [
      '7-meter payload fairing provides roughly double the usable payload volume of standard 5-meter medium/heavy launch vehicles.',
      'First stage designed for 25+ propulsive ocean-barge landings using seven throttleable BE-4 liquid methane engines.',
      'High-efficiency dual BE-3U liquid hydrogen upper stage delivers strong GTO and translunar payload mass.',
    ],
    stages: [
      { stage: 'Stage 1 (GS1 Booster)', engines: '7x BE-4 (ORSC)', propellant: 'LNG / LOX', thrustKN: '17,100 kN (SL)', ispVacSec: 340 },
      { stage: 'Stage 2 (GS2 Upper)', engines: '2x BE-3U (Open Expander)', propellant: 'LH2 / LOX', thrustKN: '1,424 kN (Vac)', ispVacSec: 445 },
    ],
  },
  {
    slug: 'vulcan-centaur',
    name: 'Vulcan Centaur (VC6)',
    operator: 'United Launch Alliance (ULA)',
    country: 'United States',
    status: 'Active',
    classTier: 'Heavy-Lift',
    reusability: 'Expendable',
    firstFlightYear: 2024,
    heightM: 61.6,
    diameterM: 5.4,
    liftoffMassTons: 547,
    liftoffThrustKN: 13100,
    payloadLeoKg: 27200,
    payloadGtoKg: 15300,
    payloadSsoKg: 21000,
    fairingDiameterM: 5.4,
    estPriceM: 110.0,
    costPerKgLeo: 4044,
    reliabilityRating: '100% Orbital Insertion',
    reliabilityDetail:
      'Certified by the U.S. Space Force for National Security Space Launch (NSSL) following two successful Cert-1 and Cert-2 certification flights in 2024.',
    launchSites: ['SLC-41 Cape Canaveral', 'SLC-3E Vandenberg SFB'],
    summary:
      'Vulcan Centaur replaces both Atlas V and Delta IV Heavy in ULA fleet, pairing two Blue Origin BE-4 methalox engines and up to six Northrop Grumman GEM 63XL solid boosters with the high-energy Centaur V hydrolox upper stage.',
    economicsAnalysis:
      'Commercial VC2/VC6 configurations range roughly $110M-$140M (~$4,044/kg in VC6 LEO config), backed by a multi-billion-dollar manifest spanning Amazon Project Kuiper and U.S. Space Force NSSL Phase 2/3 missions.',
    technicalHighlights: [
      'Modular architecture scales from 0 to 6 Northrop Grumman GEM 63XL solid rocket boosters to tailor thrust and cost per mission.',
      'Centaur V upper stage powered by dual Aerojet Rocketdyne (L3Harris) RL10C-1-1A engines achieves ~454s vacuum Isp for direct-GEO insertion.',
      'Eliminates legacy Russian RD-180 engine dependence while maintaining ULA high-accuracy orbital insertion heritage.',
    ],
    stages: [
      { stage: 'Solid Boosters (0-6x)', engines: 'Up to 6x GEM 63XL', propellant: 'HTPB Solid', thrustKN: '2,026 kN each', ispVacSec: 280 },
      { stage: 'Core Booster', engines: '2x BE-4 (ORSC)', propellant: 'LNG / LOX', thrustKN: '4,900 kN (SL)', ispVacSec: 340 },
      { stage: 'Centaur V Upper Stage', engines: '2x RL10C-1-1A', propellant: 'LH2 / LOX', thrustKN: '212 kN (Vac)', ispVacSec: 454 },
    ],
    relatedPrime: { ticker: 'LMT', name: 'Lockheed Martin', role: '50/50 joint-venture co-owner of United Launch Alliance alongside Boeing (BA).' },
  },
  {
    slug: 'ariane-6',
    name: 'Ariane 6 (A64)',
    operator: 'ArianeGroup / Arianespace',
    country: 'Europe (ESA)',
    status: 'Active',
    classTier: 'Heavy-Lift',
    reusability: 'Expendable',
    firstFlightYear: 2024,
    heightM: 63.0,
    diameterM: 5.4,
    liftoffMassTons: 860,
    liftoffThrustKN: 15000,
    payloadLeoKg: 21650,
    payloadGtoKg: 11500,
    payloadSsoKg: 15500,
    fairingDiameterM: 5.4,
    estPriceM: 125.0,
    costPerKgLeo: 5774,
    reliabilityRating: 'Early Operational Ramp',
    reliabilityDetail:
      'Completed maiden flight in July 2024 and first commercial mission in 2025; restores sovereign European medium- and heavy-lift access to space from Kourou.',
    launchSites: ['ELA-4 Guiana Space Centre, Kourou'],
    summary:
      'Ariane 6 is Europe flagship modular launch vehicle offered in two-booster (A62) and four-booster (A64) variants, featuring a restartable Vinci upper stage for multi-orbit constellation deployment.',
    economicsAnalysis:
      'Targeted at roughly EUR 75M (~$82M) for A62 and EUR 115M (~$125M, ~$5,774/kg LEO) for A64, Ariane 6 relies on European institutional missions (Galileo, Copernicus, CSO) plus 18 contracted Amazon Project Kuiper launches.',
    technicalHighlights: [
      'Restartable Vinci expander-cycle hydrolox upper stage (457s Isp) enables multi-plane satellite deployments and controlled upper-stage deorbit.',
      'Equatorial launch site at Kourou (5.2 deg N) grants ~460 m/s of Earth-rotation velocity boost for GTO missions.',
      'P120C solid rocket boosters are shared with the Vega-C first stage to increase industrial manufacturing scale.',
    ],
    stages: [
      { stage: 'Solid Boosters (A64)', engines: '4x P120C', propellant: 'HTPB Solid', thrustKN: '14,000 kN total', ispVacSec: 279 },
      { stage: 'Core Stage (LLPM)', engines: '1x Vulcain 2.1', propellant: 'LH2 / LOX', thrustKN: '1,371 kN (Vac)', ispVacSec: 432 },
      { stage: 'Upper Stage (ULPM)', engines: '1x Vinci (Restartable)', propellant: 'LH2 / LOX', thrustKN: '180 kN (Vac)', ispVacSec: 457 },
    ],
  },
  {
    slug: 'long-march-5',
    name: 'Long March 5 (CZ-5)',
    operator: 'CASC (CALT)',
    country: 'China',
    status: 'Active',
    classTier: 'Heavy-Lift',
    reusability: 'Expendable',
    firstFlightYear: 2016,
    heightM: 57.0,
    diameterM: 5.0,
    liftoffMassTons: 869,
    liftoffThrustKN: 10573,
    payloadLeoKg: 25000,
    payloadGtoKg: 14000,
    payloadSsoKg: 15000,
    fairingDiameterM: 5.2,
    estPriceM: 120.0,
    costPerKgLeo: 4800,
    reliabilityRating: '90%+ Operational Success',
    reliabilityDetail:
      'Recovered from an early 2017 anomaly to post a long uninterrupted string of strategic successes including Tiangong space station modules, Chang-e lunar sample returns, and Tianwen-1 to Mars.',
    launchSites: ['LC-101 Wenchang Space Launch Site, Hainan'],
    summary:
      'Long March 5 is China premier heavy-lift launch vehicle, utilizing modern non-toxic cryogenic kerolox side boosters and a hydrolox core to launch Tiangong modules, lunar probes, and heavy GEO communications satellites.',
    economicsAnalysis:
      'Primarily an institutional state launch vehicle with estimated mission costs around $110M-$130M (~$4,800/kg LEO on CZ-5B variant), prioritizing sovereign deep-space, LEO megaconstellation (Guowang), and space station logistics.',
    technicalHighlights: [
      'Transitioned China heavy-lift fleet away from toxic hypergolic propellants to high-pressure staged-combustion YF-100 kerolox and YF-77 hydrolox engines.',
      'CZ-5B 1.5-stage variant delivers 25-ton Tiangong core and laboratory modules directly into Low Earth Orbit.',
      'Launched from coastal Wenchang (19.6 deg N), allowing sea transport of 5-meter core stages and over-ocean drop zones.',
    ],
    stages: [
      { stage: 'Liquid Boosters (4x)', engines: '8x YF-100 (ORSC)', propellant: 'RP-1 / LOX', thrustKN: '9,600 kN (SL)', ispVacSec: 335 },
      { stage: 'Core Stage (H5-1)', engines: '2x YF-77', propellant: 'LH2 / LOX', thrustKN: '1,020 kN (SL)', ispVacSec: 428 },
      { stage: 'Stage 2 (H5-2)', engines: '2x YF-75D (Expander)', propellant: 'LH2 / LOX', thrustKN: '176 kN (Vac)', ispVacSec: 443 },
    ],
  },
  {
    slug: 'sls',
    name: 'Space Launch System (SLS Block 1)',
    operator: 'NASA / Boeing',
    country: 'United States',
    status: 'Active',
    classTier: 'Super Heavy-Lift',
    reusability: 'Expendable',
    firstFlightYear: 2022,
    heightM: 98.0,
    diameterM: 8.4,
    liftoffMassTons: 2608,
    liftoffThrustKN: 39140,
    payloadLeoKg: 95000,
    payloadGtoKg: 27000,
    payloadSsoKg: null,
    fairingDiameterM: 8.4,
    estPriceM: 2200.0,
    costPerKgLeo: 23158,
    reliabilityRating: '100% (1/1 Artemis I)',
    reliabilityDetail:
      'Flawless Artemis I uncrewed lunar orbit demonstration in November 2022; human-rated for Artemis II crewed lunar flyby and Artemis III lunar landing architecture.',
    launchSites: ['LC-39B Kennedy Space Center'],
    summary:
      'NASA Space Launch System is a super heavy-lift expendable launch vehicle built to send the Orion crew spacecraft directly on translunar injection (TLI) trajectories for the Artemis lunar exploration program.',
    economicsAnalysis:
      'At an estimated recurring production and operations cost exceeding $2.2B per flight (~$23,158/kg to LEO), SLS is the most expensive active launch vehicle per kilogram, reflecting its expendable Shuttle-derived hardware and low annual flight cadence.',
    technicalHighlights: [
      'Four flight-proven Aerojet Rocketdyne (L3Harris) RS-25 hydrolox engines (452s vacuum Isp) paired with two Northrop Grumman 5-segment solid boosters.',
      'Delivers 27+ metric tons directly to Translunar Injection (TLI) in Block 1 without orbital refueling.',
      'Core stage built by Boeing at NASA Michoud Assembly Facility with ICPS upper stage derived from Delta IV.',
    ],
    stages: [
      { stage: 'Solid Rocket Boosters (2x)', engines: '2x 5-Segment RSRMV', propellant: 'PBAN Solid', thrustKN: '32,000 kN total', ispVacSec: 269 },
      { stage: 'Core Stage', engines: '4x RS-25 (FFSC Hydrolox)', propellant: 'LH2 / LOX', thrustKN: '7,440 kN (SL)', ispVacSec: 452 },
      { stage: 'ICPS Upper Stage', engines: '1x RL10B-2', propellant: 'LH2 / LOX', thrustKN: '110 kN (Vac)', ispVacSec: 465 },
    ],
    relatedPrime: { ticker: 'BA', name: 'The Boeing Company', role: 'Prime contractor for the SLS Core Stage and future Exploration Upper Stage (EUS).' },
  },
  {
    slug: 'h3',
    name: 'H3 (H3-24L)',
    operator: 'JAXA / Mitsubishi Heavy Industries',
    country: 'Japan',
    status: 'Active',
    classTier: 'Medium-Lift',
    reusability: 'Expendable',
    firstFlightYear: 2023,
    heightM: 63.0,
    diameterM: 5.2,
    liftoffMassTons: 574,
    liftoffThrustKN: 11200,
    payloadLeoKg: 16500,
    payloadGtoKg: 6500,
    payloadSsoKg: 12000,
    fairingDiameterM: 5.2,
    estPriceM: 55.0,
    costPerKgLeo: 3333,
    reliabilityRating: 'Operational Post-TF2',
    reliabilityDetail:
      'Following a second-stage ignition failure on its 2023 debut, H3 achieved consecutive orbital successes starting in 2024 and is now Japan primary workhorse launcher.',
    launchSites: ['LA-Y2 Tanegashima Space Center'],
    summary:
      'H3 is Japan next-generation liquid-hydrogen launch vehicle built by JAXA and Mitsubishi Heavy Industries to halve the launch cost of its predecessor H-IIA while supporting institutional, ISS HTV-X cargo, and commercial GTO missions.',
    economicsAnalysis:
      'Engineered to hit roughly $50M-$55M for commercial configurations (~$3,333/kg in H3-24L LEO config), H3 leverages automotive-grade electronics and simplified LE-9 expander-bleed engines to compete in the expendable medium-lift market.',
    technicalHighlights: [
      'First operational first-stage rocket powered by an expander-bleed cycle hydrolox engine (LE-9), improving inherent reliability and reducing parts count.',
      'Modular naming (H3-30S, H3-22S, H3-24L) scales from zero to four SRB-3 solid strap-on boosters.',
      'Primary launch vehicle for Japan HTV-X ISS/Gateway cargo resupply spacecraft and QZSS navigation satellites.',
    ],
    stages: [
      { stage: 'Solid Boosters (H3-24)', engines: '4x SRB-3', propellant: 'HTPB Solid', thrustKN: '8,632 kN total', ispVacSec: 284 },
      { stage: 'Stage 1 (Core)', engines: '2x LE-9 (Expander Bleed)', propellant: 'LH2 / LOX', thrustKN: '2,942 kN (Vac)', ispVacSec: 425 },
      { stage: 'Stage 2 (Upper)', engines: '1x LE-5B-3', propellant: 'LH2 / LOX', thrustKN: '137 kN (Vac)', ispVacSec: 448 },
    ],
  },
  {
    slug: 'soyuz-2',
    name: 'Soyuz-2.1b / Fregat',
    operator: 'Roscosmos / Progress RCC',
    country: 'Russia',
    status: 'Active',
    classTier: 'Medium-Lift',
    reusability: 'Expendable',
    firstFlightYear: 2006,
    heightM: 46.3,
    diameterM: 10.3,
    liftoffMassTons: 312,
    liftoffThrustKN: 4147,
    payloadLeoKg: 8200,
    payloadGtoKg: 3250,
    payloadSsoKg: 4900,
    fairingDiameterM: 4.1,
    estPriceM: 48.5,
    costPerKgLeo: 5915,
    reliabilityRating: '97%+ Across 150+ Flights',
    reliabilityDetail:
      'Modernized digital flight-control successor to the R-7 family, maintaining high flight heritage across ISS crewed Soyuz MS, Progress cargo, GLONASS, and Russian institutional satellites.',
    launchSites: ['Baikonur Cosmodrome', 'Plesetsk Cosmodrome', 'Vostochny Cosmodrome'],
    summary:
      'Soyuz-2 is Russia modernized medium-lift workhorse launcher featuring digital avionics, upgraded RD-0124 third-stage propulsion, and an optional restartable Fregat upper stage.',
    economicsAnalysis:
      'Historically priced near $48M-$50M (~$5,915/kg LEO) on the commercial market prior to 2022 sanctions, Soyuz-2 now serves primarily Russian civil, ISS crew/cargo, and military launch manifests.',
    technicalHighlights: [
      'Signature Korolev Cross four-booster parallel staging around a central sustainer core burning RP-1 kerosene and LOX.',
      'Upgraded RD-0124 third-stage engine provides 359s vacuum Isp, boosting payload capacity by more than 1 ton over legacy Soyuz-U.',
      'Proven cold-weather launch operations from high-latitude Russian cosmodromes.',
    ],
    stages: [
      { stage: 'Boosters (4x)', engines: '4x RD-107A (4 chambers each)', propellant: 'RP-1 / LOX', thrustKN: '3,356 kN (SL)', ispVacSec: 314 },
      { stage: 'Core Stage (Blok A)', engines: '1x RD-108A', propellant: 'RP-1 / LOX', thrustKN: '792 kN (SL)', ispVacSec: 321 },
      { stage: 'Stage 3 (Blok I)', engines: '1x RD-0124', propellant: 'RP-1 / LOX', thrustKN: '294 kN (Vac)', ispVacSec: 359 },
    ],
  },
  {
    slug: 'vega-c',
    name: 'Vega-C',
    operator: 'Avio / Arianespace',
    country: 'Italy / Europe (ESA)',
    status: 'Active',
    classTier: 'Small-Lift',
    reusability: 'Expendable',
    firstFlightYear: 2022,
    heightM: 34.8,
    diameterM: 3.4,
    liftoffMassTons: 210,
    liftoffThrustKN: 4500,
    payloadLeoKg: 3300,
    payloadGtoKg: null,
    payloadSsoKg: 2300,
    fairingDiameterM: 3.3,
    estPriceM: 40.0,
    costPerKgLeo: 12121,
    reliabilityRating: 'Return-to-Flight Certified',
    reliabilityDetail:
      'Returned to flight in December 2024 with a redesigned Zefiro 40 carbon-carbon nozzle insert after its 2022 VV22 anomaly, restoring Europe dedicated SSO small-to-medium launcher.',
    launchSites: ['ELV Guiana Space Centre, Kourou'],
    summary:
      'Vega-C is Europe four-stage solid-and-liquid small-to-medium launcher optimized for Sun-Synchronous Orbit (SSO) Earth observation satellites like ESA Copernicus Sentinel missions.',
    economicsAnalysis:
      'Priced near $40M per dedicated launch (~$12,121/kg LEO; ~$17,390/kg SSO), Vega-C sits between dedicated micro-launchers like Electron and medium-lift vehicles, utilizing SSMS dispensers for multi-satellite rideshares.',
    technicalHighlights: [
      'Shares its massive P120C carbon-epoxy first-stage solid motor directly with Ariane 6 side boosters.',
      'Restartable AVUM+ liquid hypergolic fourth stage enables multi-altitude orbital insertion and controlled deorbit.',
      'Designed specifically for 700 km polar Sun-Synchronous Orbit Earth-observation spacecraft.',
    ],
    stages: [
      { stage: 'Stage 1', engines: '1x P120C', propellant: 'HTPB Solid', thrustKN: '4,500 kN (Max)', ispVacSec: 279 },
      { stage: 'Stage 2', engines: '1x Zefiro 40', propellant: 'HTPB Solid', thrustKN: '1,304 kN (Vac)', ispVacSec: 294 },
      { stage: 'Stage 3', engines: '1x Zefiro 9', propellant: 'HTPB Solid', thrustKN: '314 kN (Vac)', ispVacSec: 296 },
      { stage: 'Stage 4 (AVUM+)', engines: '1x RD-843', propellant: 'UDMH / N2O4', thrustKN: '2.45 kN (Vac)', ispVacSec: 316 },
    ],
  },
  {
    slug: 'firefly-alpha',
    name: 'Firefly Alpha',
    operator: 'Firefly Aerospace',
    country: 'United States',
    status: 'Active',
    classTier: 'Small-Lift',
    reusability: 'Expendable',
    firstFlightYear: 2021,
    heightM: 29.6,
    diameterM: 1.8,
    liftoffMassTons: 54.0,
    liftoffThrustKN: 736,
    payloadLeoKg: 1030,
    payloadGtoKg: null,
    payloadSsoKg: 745,
    fairingDiameterM: 2.2,
    estPriceM: 15.0,
    costPerKgLeo: 14563,
    reliabilityRating: 'Tactically Responsive Certified',
    reliabilityDetail:
      'Demonstrated the U.S. Space Force Victus Nox 24-hour rapid-response launch from call-up to orbit, validating responsive national security small-lift capabilities.',
    launchSites: ['SLC-2W Vandenberg SFB', 'SLC-20 Cape Canaveral (planned)', 'Wallops MARS (planned)'],
    summary:
      'Firefly Alpha is an all-carbon-composite 1-metric-ton-class small launch vehicle built for dedicated commercial smallsats and U.S. Space Force tactically responsive space missions.',
    economicsAnalysis:
      'Targeted at ~$15M per dedicated flight (~$14,563/kg to LEO), Alpha fills the 1,000 kg gap between Rocket Lab Electron (300 kg) and medium-lift vehicles, offering roughly half the $/kg of smaller dedicated micro-launchers.',
    technicalHighlights: [
      'Powered by four Reaver 1 tap-off-cycle kerolox engines on Stage 1 and a single Lightning 1 engine on Stage 2.',
      'All-carbon-composite tank and airframe architecture maximizes payload mass fraction.',
      'Proved 24-hour tactical launch readiness for U.S. Space Force Space Systems Command on the Victus Nox mission.',
    ],
    stages: [
      { stage: 'Stage 1', engines: '4x Reaver 1 (Tap-Off Cycle)', propellant: 'RP-1 / LOX', thrustKN: '736 kN (SL)', ispVacSec: 296 },
      { stage: 'Stage 2', engines: '1x Lightning 1 (Tap-Off Cycle)', propellant: 'RP-1 / LOX', thrustKN: '70.1 kN (Vac)', ispVacSec: 322 },
    ],
    relatedPrime: { ticker: 'NOC', name: 'Northrop Grumman', role: 'Partnering with Firefly Aerospace on the medium-lift Eclipse (MLV) rocket and Antares 330 first stage.' },
  },
];
