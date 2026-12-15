export interface DefensePrimeProfile {
  ticker: string;
  exchange: string;
  headquarters: string;
  founded: number;
  summary: string;
  businessModel: string;
  flagshipPrograms: { name: string; domain: string; role: string }[];
  financialHighlights: string[];
  keyRisks: string[];
  relatedCalculators: { title: string; href: string; note: string }[];
}

export const DEFENSE_PRIME_PROFILES: Record<string, DefensePrimeProfile> = {
  BA: {
    ticker: 'BA',
    exchange: 'NYSE',
    headquarters: 'Arlington, Virginia',
    founded: 1916,
    summary:
      'The Boeing Company is one of two global widebody and narrowbody commercial airframe duopolists alongside a major defense, space, and global services portfolio.',
    businessModel:
      'Boeing reports across Commercial Airplanes (BCA), Defense, Space & Security (BDS), and Global Services (BGS). Commercial delivery cadence on the 737 MAX and 787 drives cash-flow inflection, while fixed-price defense development contracts and Starliner charges have historically pressured operating margins.',
    flagshipPrograms: [
      { name: '737 MAX & 787 Dreamliner', domain: 'Commercial Aviation', role: 'High-volume narrowbody and widebody commercial airframes driving backlog and delivery cash flow.' },
      { name: 'KC-46A Pegasus & F-15EX Eagle II', domain: 'Defense Aviation', role: 'Aerial refueling tanker and fourth-generation-plus tactical fighter production for the U.S. Air Force.' },
      { name: 'Space Launch System (SLS) Core Stage', domain: 'Deep Space', role: 'Prime contractor for NASA Artemis SLS core stage, upper stage, and avionics.' },
      { name: 'Boeing Global Services', domain: 'Aftermarket', role: 'High-margin spares, maintenance, training, and digital fleet analytics for commercial and defense operators.' },
    ],
    financialHighlights: [
      'Generates the largest top-line revenue in the 12-prime SEC 10-K peer group, anchored by commercial jet deliveries and aftermarket services.',
      'Substantial R&D outlays fund next-generation certification programs, autonomous platforms, and manufacturing quality modernization.',
      'Operating cash flow recovery depends on stabilizing 737/787 production rates and retiring fixed-price defense development losses.',
    ],
    keyRisks: [
      'FAA production-rate caps, supply-chain bottlenecks, and quality-control remediation costs on commercial aircraft lines.',
      'Cost-overrun exposure on legacy fixed-price defense and human spaceflight contracts (KC-46A, VC-25B, CST-100 Starliner).',
      'Balance-sheet leverage accumulated during multi-year commercial delivery disruptions.',
    ],
    relatedCalculators: [
      { title: 'Mach & ISA Airspeed Calculator', href: '/calculators/mach-speed/', note: 'Model subsonic cruise and supersonic tactical flight regimes.' },
      { title: 'Rocket Delta-V Calculator', href: '/calculators/rocket-delta-v/', note: 'Evaluate SLS and upper-stage propulsion mass ratios.' },
    ],
  },
  RTX: {
    ticker: 'RTX',
    exchange: 'NYSE',
    headquarters: 'Arlington, Virginia',
    founded: 1922,
    summary:
      'RTX Corporation combines commercial and military jet propulsion (Pratt & Whitney), aerospace systems (Collins Aerospace), and integrated air and missile defense (Raytheon).',
    businessModel:
      'RTX balances long-cycle commercial aerospace aftermarket revenue with high-demand missile, radar, and air-defense interceptor production. The dual commercial-defense footprint provides strong operating cash flow across defense budget cycles.',
    flagshipPrograms: [
      { name: 'Pratt & Whitney GTF & F135', domain: 'Propulsion', role: 'Geared Turbofan commercial engines and sole-source propulsion for the F-35 Lightning II.' },
      { name: 'Patriot Air & Missile Defense & LTAMDS', domain: 'Air Defense', role: 'Global surface-to-air missile defense architecture and next-generation 360-degree GaN radar.' },
      { name: 'AMRAAM, Standard Missile (SM-3/SM-6) & Tomahawk', domain: 'Precision Munitions', role: 'High-priority tactical missiles and hypersonic/ballistic interceptors for U.S. and allied forces.' },
      { name: 'Collins Aerospace Avionics & Aerostructures', domain: 'Aerospace Systems', role: 'Flight decks, actuation, interiors, and mission communications across commercial and military fleets.' },
    ],
    financialHighlights: [
      'Ranks among the top two defense and aerospace primes by revenue and leads the peer group in audited operating cash flow.',
      'High commercial flight-hour utilization drives recurring high-margin Pratt & Whitney and Collins aftermarket parts and MRO revenue.',
      'Multi-year munitions replenishment contracts from U.S. and NATO customers provide multi-year Raytheon backlog visibility.',
    ],
    keyRisks: [
      'Pratt & Whitney GTF powdered-metal inspection and fleet-remediation compensation costs.',
      'Solid-rocket motor and microelectronics supply-chain constraints affecting missile delivery ramp rates.',
      'Export-control and ITAR regulatory dependencies across allied foreign military sales (FMS).',
    ],
    relatedCalculators: [
      { title: 'Radar Horizon Distance Calculator', href: '/calculators/radar-horizon/', note: 'Compute 4/3-Earth RF detection ranges for ground and airborne radars.' },
      { title: 'Mach & ISA Airspeed Calculator', href: '/calculators/mach-speed/', note: 'Benchmark supersonic interceptor and cruise-missile speeds.' },
    ],
  },
  LMT: {
    ticker: 'LMT',
    exchange: 'NYSE',
    headquarters: 'Bethesda, Maryland',
    founded: 1995,
    summary:
      'Lockheed Martin is the world\'s largest pure-play defense prime contractor, spanning fifth-generation stealth fighters, missile defense, rotary aviation, and military space systems.',
    businessModel:
      'Lockheed Martin operates four segments: Aeronautics, Missiles and Fire Control (MFC), Rotary and Mission Systems (RMS), and Space. Revenue is heavily weighted toward U.S. Department of Defense and allied FMS programs with multi-decade sustainment tails.',
    flagshipPrograms: [
      { name: 'F-35 Lightning II Joint Strike Fighter', domain: 'Aeronautics', role: 'Fifth-generation stealth multirole fighter program representing the cornerstone of U.S. and allied tactical airpower.' },
      { name: 'THAAD, PAC-3 MSE & HIMARS / GMLRS', domain: 'Missiles & Fire Control', role: 'Ballistic missile defense interceptors and precision artillery rockets in high global demand.' },
      { name: 'Aegis Combat System & Sikorsky Helicopters', domain: 'Rotary & Mission Systems', role: 'Naval integrated air and missile defense software/radars alongside Black Hawk and CH-53K rotorcraft.' },
      { name: 'Orion Spacecraft, GPS III & Next-Gen OPIR', domain: 'Space', role: 'Deep-space human exploration, resilient PNT satellites, and missile-warning space architectures.' },
    ],
    financialHighlights: [
      'Consistently converts net income into strong operating cash flow through milestone billing and long-term sustainment contracts.',
      'Missiles and Fire Control delivers some of the highest operating margins across the traditional defense prime cohort.',
      'Disciplined internal R&D spending supplements customer-funded development on hypersonics, C4ISR, and stealth modernization.',
    ],
    keyRisks: [
      'F-35 TR-3 software/hardware integration schedules and customer delivery acceptance timing.',
      'Fixed-price classified program charges and cost-inflation sensitivity on multi-year production lots.',
      'High concentration in U.S. federal defense appropriations and continuing-resolution timing.',
    ],
    relatedCalculators: [
      { title: 'Radar Horizon Distance Calculator', href: '/calculators/radar-horizon/', note: 'Model Aegis and THAAD line-of-sight radar horizons.' },
      { title: 'Orbital Mechanics Calculator', href: '/calculators/orbital-mechanics/', note: 'Calculate GPS III MEO and OPIR GEO orbital periods.' },
    ],
  },
  GD: {
    ticker: 'GD',
    exchange: 'NYSE',
    headquarters: 'Reston, Virginia',
    founded: 1952,
    summary:
      'General Dynamics pairs premier ultra-long-range business aviation (Gulfstream) with nuclear submarine shipbuilding, armored combat vehicles, and federal IT mission systems.',
    businessModel:
      'GD operates four balanced segments: Aerospace (Gulfstream and Jet Aviation), Marine Systems (Electric Boat, Bath Iron Works, NASSCO), Combat Systems, and Technologies (GDIT and Mission Systems). Gulfstream deliveries provide commercial margin torque alongside multi-decade Navy shipbuilding backlogs.',
    flagshipPrograms: [
      { name: 'Gulfstream G700 & G800', domain: 'Business Aviation', role: 'Flagship ultra-long-range business jets driving Aerospace segment revenue and margin expansion.' },
      { name: 'Columbia-Class & Virginia-Class Submarines', domain: 'Marine Systems', role: 'Lead shipyard for U.S. Navy ballistic-missile (SSBN) and fast-attack (SSN) nuclear submarines.' },
      { name: 'M1 Abrams, Stryker & 155mm Munitions', domain: 'Combat Systems', role: 'Tracked and wheeled combat vehicles plus artillery ammunition production for U.S. and European armies.' },
      { name: 'GDIT Cloud, Cyber & C5ISR', domain: 'Technologies', role: 'Enterprise IT modernization, intelligence mission support, and secure tactical communications.' },
    ],
    financialHighlights: [
      'Maintains one of the cleanest margin profiles among diversified defense primes, supported by Gulfstream scale and Combat Systems profitability.',
      'Operating cash flow consistently exceeds net income, supporting steady dividend growth and share repurchases.',
      'Marine Systems backlog stretches well into the 2030s on multi-boat Navy submarine block buys.',
    ],
    keyRisks: [
      'Shipyard labor retention and submarine supply-chain bottlenecks affecting Marine Systems margins.',
      'Cyclicality in corporate jet demand and FAA certification timelines for new Gulfstream models.',
      'Wage inflation and competitive bidding pressure in federal IT services.',
    ],
    relatedCalculators: [
      { title: 'Mach & ISA Airspeed Calculator', href: '/calculators/mach-speed/', note: 'Compute high-subsonic Mach 0.90+ Gulfstream cruise true airspeed.' },
      { title: 'Radar Horizon Distance Calculator', href: '/calculators/radar-horizon/', note: 'Calculate naval mast radar horizons for surface combatants.' },
    ],
  },
  GE: {
    ticker: 'GE',
    exchange: 'NYSE',
    headquarters: 'Evendale, Ohio',
    founded: 1892,
    summary:
      'GE Aerospace is the world\'s premier commercial and military jet engine franchise following the 2024 spin-off of GE Vernova, powering roughly three-quarters of global commercial flights.',
    businessModel:
      'GE Aerospace follows a classic razor-and-blade propulsion model: new engines (CFM LEAP, GEnx, GE9X) are installed at modest initial margins, generating decades of high-margin shop visits, spare parts, and power-by-the-hour service agreements.',
    flagshipPrograms: [
      { name: 'CFM LEAP (with Safran)', domain: 'Narrowbody Propulsion', role: 'High-volume turbofan powering the Airbus A320neo family and sole-source on the Boeing 737 MAX.' },
      { name: 'GEnx, GE90 & GE9X', domain: 'Widebody Propulsion', role: 'High-bypass widebody turbofans for the Boeing 787, 777, and 777X programs.' },
      { name: 'F110, F414 & T901 Engines', domain: 'Defense Propulsion', role: 'Tactical fighter and rotorcraft propulsion for F-15, F-16, F/A-18, and U.S. Army aviation.' },
      { name: 'XA100 / Next-Gen Adaptive Cycle', domain: 'Propulsion R&D', role: 'Variable-cycle propulsion technology targeting next-generation combat aircraft thermal and range requirements.' },
    ],
    financialHighlights: [
      'Leads the 12-company aerospace peer group in total audited net income and posts one of the highest net margins among hardware manufacturers.',
      'Over 70% of Commercial Engines & Services revenue derives from recurring aftermarket services and spare parts.',
      'Strong operating cash flow conversion funds sustained R&D in open-fan (RISE) and ceramic matrix composite (CMC) architectures.',
    ],
    keyRisks: [
      'Aerospace forging, casting, and turbine-blade supply-chain constraints limiting new engine and spare-part output.',
      'Commercial airline traffic downturns reducing flight hours and deferring engine shop visits.',
      'Durability and hot-section maintenance costs on early-generation LEAP engines in harsh operating environments.',
    ],
    relatedCalculators: [
      { title: 'Mach & ISA Airspeed Calculator', href: '/calculators/mach-speed/', note: 'Evaluate airframe Mach numbers and ISA temperature effects on engine inlet conditions.' },
      { title: 'Thrust-to-Weight Ratio Calculator', href: '/calculators/thrust-to-weight/', note: 'Benchmark propulsion thrust margins against vehicle mass.' },
    ],
  },
  NOC: {
    ticker: 'NOC',
    exchange: 'NYSE',
    headquarters: 'Falls Church, Virginia',
    founded: 1939,
    summary:
      'Northrop Grumman is a strategic deterrence, stealth aerospace, space payload, and solid-rocket propulsion prime leading two legs of the U.S. nuclear triad.',
    businessModel:
      'Northrop Grumman operates four divisions: Aeronautics Systems, Defense Systems, Mission Systems, and Space Systems. High-margin Mission Systems sensors and radars balance early-stage development on B-21 Raider and Sentinel ICBM.',
    flagshipPrograms: [
      { name: 'B-21 Raider Stealth Bomber', domain: 'Aeronautics', role: 'Next-generation sixth-generation penetrating stealth bomber in low-rate initial production for the U.S. Air Force.' },
      { name: 'LGM-35A Sentinel GBSD', domain: 'Strategic Deterrence', role: 'Ground-based intercontinental ballistic missile replacement modernizing the land leg of the U.S. nuclear triad.' },
      { name: 'Solid Rocket Motors & Cygnus', domain: 'Space & Propulsion', role: 'SLS five-segment solid rocket boosters, tactical rocket motors, and ISS cargo resupply spacecraft.' },
      { name: 'AN/APG-83 SABR & IBCS', domain: 'Mission Systems', role: 'AESA fire-control radars, electronic warfare suites, and Integrated Battle Command System.' },
    ],
    financialHighlights: [
      'Delivers double-digit audited net profit margins, outperforming the average traditional defense hardware prime.',
      'Mission Systems AESA radars, microelectronics, and C4ISR software provide resilient, high-margin earnings.',
      'Solid-rocket propulsion capacity expansion positions NOC as a critical merchant supplier across space launch and missile defense.',
    ],
    keyRisks: [
      'Cost-growth scrutiny and Nunn-McCurdy restructuring dynamics on the Sentinel ICBM program.',
      'Fixed-price production-lot inflation risk on initial B-21 Raider LRIP tranches.',
      'Cancellation or restructuring risk on large classified space architectures.',
    ],
    relatedCalculators: [
      { title: 'Radar Horizon Distance Calculator', href: '/calculators/radar-horizon/', note: 'Estimate AESA radar line-of-sight horizons across flight altitudes.' },
      { title: 'Hohmann Transfer Delta-V Calculator', href: '/calculators/hohmann-transfer/', note: 'Model Cygnus and defense satellite orbital transfer maneuvers.' },
    ],
  },
  LHX: {
    ticker: 'LHX',
    exchange: 'NYSE',
    headquarters: 'Melbourne, Florida',
    founded: 2019,
    summary:
      'L3Harris Technologies is a pure-play defense electronics, tactical communications, ISR, space payload, and solid-rocket propulsion prime strengthened by its acquisition of Aerojet Rocketdyne.',
    businessModel:
      'LHX focuses on agile, high-technology subsystems across Space & Airborne Systems, Integrated Mission Systems, Communication Systems, and Aerojet Rocketdyne. Its commercial-model tactical radios and electro-optical sensors generate attractive margins and cash conversion.',
    flagshipPrograms: [
      { name: 'Aerojet Rocketdyne RS-25, RL10 & Tactical SRMs', domain: 'Propulsion', role: 'Cryogenic hydrolox space engines for SLS/Vulcan and solid rocket motors for Patriot, THAAD, and Javelin.' },
      { name: 'Falcon IV Tactical Radios & Link 16', domain: 'Communications', role: 'Software-defined encrypted tactical radios and resilient military datalink terminals.' },
      { name: 'Space Development Agency Tracking Layer', domain: 'Space Payloads', role: 'LEO infrared missile-tracking satellites designed to detect hypersonic glide vehicles.' },
      { name: 'WESCAM MX-Series EO/IR Sensors', domain: 'ISR', role: 'Electro-optical and infrared targeting turrets deployed across manned aircraft and UAVs.' },
    ],
    financialHighlights: [
      'Generates strong operating cash flow relative to net income, aided by working-capital discipline and commercial-style radio contracts.',
      'Aerojet Rocketdyne vertically integrates LHX into the constrained U.S. solid rocket motor and upper-stage propulsion industrial base.',
      'Diversified subsystem exposure spreads revenue across hundreds of U.S. and allied platforms rather than a single airframe.',
    ],
    keyRisks: [
      'Integration execution and capital-expenditure requirements to modernize legacy Aerojet Rocketdyne factories.',
      'Fixed-price development risk on rapid-turnaround LEO missile-tracking constellations.',
      'Post-acquisition leverage and interest-expense management.',
    ],
    relatedCalculators: [
      { title: 'Rocket Delta-V Calculator', href: '/calculators/rocket-delta-v/', note: 'Evaluate RL10 hydrolox (465s Isp) and RS-25 stage performance.' },
      { title: 'Satellite Link Budget Calculator', href: '/calculators/satellite-link-budget/', note: 'Calculate LEO missile-tracking RF path loss and latency.' },
    ],
  },
  HII: {
    ticker: 'HII',
    exchange: 'NYSE',
    headquarters: 'Newport News, Virginia',
    founded: 2011,
    summary:
      'Huntington Ingalls Industries is the largest military shipbuilder in the United States, serving as the sole designer and builder of nuclear-powered aircraft carriers and a core producer of submarines and destroyers.',
    businessModel:
      'HII operates Ingalls Shipbuilding, Newport News Shipbuilding, and Mission Technologies. Nearly all revenue is anchored by long-term U.S. Navy fleet-construction, refueling, and modernization contracts, supplemented by unmanned maritime and cyber/C5ISR services.',
    flagshipPrograms: [
      { name: 'Gerald R. Ford-Class Aircraft Carriers', domain: 'Nuclear Carriers', role: 'Sole-source nuclear-powered supercarrier construction and mid-life Refueling and Complex Overhaul (RCOH).' },
      { name: 'Virginia-Class & Columbia-Class Submarines', domain: 'Nuclear Submarines', role: 'Teaming partner with General Dynamics Electric Boat on U.S. Navy nuclear submarine production.' },
      { name: 'Arleigh Burke-Class Destroyers & Amphibious Ships', domain: 'Surface Combatants', role: 'Flight III guided-missile destroyers and America/San Antonio-class amphibious assault ships.' },
      { name: 'REMUS Unmanned Underwater Vehicles', domain: 'Mission Technologies', role: 'Autonomous undersea mine-countermeasure and seabed warfare vehicles plus C5ISR integration.' },
    ],
    financialHighlights: [
      'Multi-decade U.S. Navy shipbuilding backlog provides high top-line visibility unmatched in most industrial sectors.',
      'Lower R&D intensity reflects customer-funded naval architecture development and mature ship-class serial production.',
      'Operating cash flow closely tracks milestone completions and contract-incentive fee realization.',
    ],
    keyRisks: [
      'Skilled shipyard craft-labor shortages and elevated turnover compressing labor efficiency and operating margins.',
      'Pre-inflation fixed-price shipbuilding contracts written prior to post-2021 wage and material cost surges.',
      'Concentration in a single customer (U.S. Navy) and multi-year congressional shipbuilding budget debates.',
    ],
    relatedCalculators: [
      { title: 'Radar Horizon Distance Calculator', href: '/calculators/radar-horizon/', note: 'Calculate shipboard SPY-6 radar horizons against sea-skimming threats.' },
      { title: 'Satellite Link Budget Calculator', href: '/calculators/satellite-link-budget/', note: 'Model naval X-band and Ka-band satellite communications link loss.' },
    ],
  },
  TDG: {
    ticker: 'TDG',
    exchange: 'NYSE',
    headquarters: 'Cleveland, Ohio',
    founded: 1993,
    summary:
      'TransDigm Group is a specialized aerospace component manufacturer focused on proprietary, sole-source aircraft parts with high aftermarket replacement demand.',
    businessModel:
      'TransDigm operates a decentralized, private-equity-inspired operating model across dozens of niche aerospace subsidiaries. Roughly 90% of net sales come from proprietary products, and over half of revenue (and a much larger share of EBITDA) comes from high-margin commercial and defense aftermarket spares.',
    flagshipPrograms: [
      { name: 'Cockpit & Cabin Security Systems', domain: 'Airframe Systems', role: 'Proprietary flight-deck doors, locking systems, seatbelts, and safety restraints.' },
      { name: 'Specialized Actuators, Pumps & Valves', domain: 'Power & Control', role: 'Sole-source mechanical, electro-mechanical, and hydraulic flight-control components.' },
      { name: 'Ignition Systems, Batteries & Audio', domain: 'Avionics & Power', role: 'FAA-certified turbine ignition exciters, aircraft batteries, and cockpit audio controls.' },
      { name: 'Defense Parachutes & Arresting Gear', domain: 'Defense Niche', role: 'Military personnel parachutes, cargo aerial-delivery systems, and carrier arresting hardware.' },
    ],
    financialHighlights: [
      'Posts one of the highest audited net margins among all hardware aerospace companies, far exceeding traditional airframe primes.',
      'Operating cash flow consistently matches or exceeds net income, supporting regular special dividends and disciplined bolt-on M&A.',
      'Low direct R&D-to-revenue ratio reflects targeted engineering on certified proprietary parts rather than speculative clean-sheet airframes.',
    ],
    keyRisks: [
      'High financial leverage deliberately maintained to optimize capital returns, creating refinancing and interest-rate sensitivity.',
      'Department of Defense pricing scrutiny on sole-source spare-parts procurement.',
      'Dependence on global commercial airline revenue passenger kilometers (RPKs) and fleet utilization.',
    ],
    relatedCalculators: [
      { title: 'Mach & ISA Airspeed Calculator', href: '/calculators/mach-speed/', note: 'Model commercial flight-level speeds and atmospheric density.' },
      { title: 'Launch Cost $/kg Calculator', href: '/calculators/launch-cost-per-kg/', note: 'Compare aerospace hardware unit economics across orbital platforms.' },
    ],
  },
  PLTR: {
    ticker: 'PLTR',
    exchange: 'NASDAQ',
    headquarters: 'Denver, Colorado',
    founded: 2003,
    summary:
      'Palantir Technologies builds mission-critical defense AI, battlefield command-and-control software, and enterprise ontology platforms for U.S. government, allied militaries, and commercial enterprises.',
    businessModel:
      'Unlike capital-intensive hardware primes, Palantir delivers high-gross-margin software platforms (Gotham, Foundry, Apollo, and AIP) deployed across classified defense networks, satellite-tasking workflows, and commercial supply chains.',
    flagshipPrograms: [
      { name: 'Palantir Gotham & Maven Smart System', domain: 'Defense AI', role: 'AI-enabled targeting, sensor fusion, and joint all-domain command and control (JADC2) for U.S. DoD.' },
      { name: 'TITAN Ground Station', domain: 'Space & ISR', role: 'Prime contractor for the U.S. Army Tactical Intelligence Targeting Access Node integrating LEO satellite data.' },
      { name: 'Artificial Intelligence Platform (AIP)', domain: 'Commercial & Defense AI', role: 'Enterprise LLM orchestration and operational decision-making layer driving rapid commercial revenue growth.' },
      { name: 'Apollo Continuous Delivery', domain: 'Edge Software', role: 'Autonomous software deployment across air-gapped, tactical edge, and space-based compute nodes.' },
    ],
    financialHighlights: [
      'Achieves the highest audited net profit margin in the entire 12-company AerospaceQuant peer group.',
      'Operating cash flow exceeds net income by a wide margin due to upfront software billings and low capital-expenditure requirements.',
      'High R&D intensity (>12% of revenue) sustains software product velocity across defense AI and orbital edge analytics.',
    ],
    keyRisks: [
      'Lumpiness in large government contract awards and federal budget appropriation cycles.',
      'Intense competition from hyperscale cloud providers and emerging defense-tech software startups.',
      'Elevated equity valuation multiples sensitive to commercial AIP growth deceleration.',
    ],
    relatedCalculators: [
      { title: 'Satellite Link Budget Calculator', href: '/calculators/satellite-link-budget/', note: 'Analyze LEO ISR downlink latency and path loss feeding TITAN ground nodes.' },
      { title: 'Orbital Mechanics Calculator', href: '/calculators/orbital-mechanics/', note: 'Calculate LEO revisit rates and ground-horizon footprints for ISR satellites.' },
    ],
  },
  KTOS: {
    ticker: 'KTOS',
    exchange: 'NASDAQ',
    headquarters: 'San Diego, California',
    founded: 1994,
    summary:
      'Kratos Defense & Security Solutions develops affordable unmanned tactical drones, jet-powered target aircraft, hypersonic test vehicles, small turbine engines, and software-defined satellite ground systems.',
    businessModel:
      'Kratos focuses on rapid, low-cost, internally funded defense hardware development (collaborative combat aircraft, attritable drones, and virtualized satcom ground networks) aimed at high-volume Pentagon procurement.',
    flagshipPrograms: [
      { name: 'XQ-58A Valkyrie & Tactical Drones', domain: 'Unmanned Systems', role: 'Low-cost, runway-independent attritable unmanned combat aerial vehicle (UCAV) for loyal-wingman missions.' },
      { name: 'BQM-167A & BQM-177A Aerial Targets', domain: 'Target Drones', role: 'High-performance subsonic jet targets used by U.S. and allied navies and air forces for live-fire training.' },
      { name: 'OpenSpace Satellite Ground Platform', domain: 'Space & SatCom', role: 'Virtualized, software-defined RF ground architecture supporting multi-orbit satellite constellations.' },
      { name: 'Kratos Turbine Technologies & Hypersonics', domain: 'Propulsion', role: 'Low-cost turbojets for cruise missiles/drones and Erinyes/MACH-TB hypersonic flight-test boosters.' },
    ],
    financialHighlights: [
      'Transitioning from heavy internal R&D and bid-and-proposal investment toward positive GAAP net income as production ramps.',
      'Small-turbine propulsion and unmanned target franchises provide recurring manufacturing demand.',
      'Working-capital outlays for inventory and test-vehicle builds currently weigh on near-term operating cash flow.',
    ],
    keyRisks: [
      'Timing of large U.S. Air Force / Marine Corps program-of-record production awards for XQ-58A Valkyrie.',
      'Fixed-price contract exposure on target drones and satellite ground-system modernization.',
      'Competition from both Tier-1 primes and venture-backed autonomous drone manufacturers.',
    ],
    relatedCalculators: [
      { title: 'Mach & ISA Airspeed Calculator', href: '/calculators/mach-speed/', note: 'Model high-subsonic target drones and Mach 5+ hypersonic test profiles.' },
      { title: 'Satellite Link Budget Calculator', href: '/calculators/satellite-link-budget/', note: 'Compute RF path loss for OpenSpace multi-orbit satcom ground terminals.' },
    ],
  },
  RKLB: {
    ticker: 'RKLB',
    exchange: 'NASDAQ',
    headquarters: 'Long Beach, California',
    founded: 2006,
    summary:
      'Rocket Lab USA is an end-to-end orbital launch provider and space-systems manufacturer operating the Electron small-lift rocket and developing the reusable medium-lift Neutron launch vehicle.',
    businessModel:
      'Rocket Lab combines two synergistic pillars: Launch Services (Electron orbital launches and HASTE suborbital hypersonic tests) and Space Systems (satellite buses, reaction wheels, star trackers, solar arrays, and flight software). Space Systems accounts for the majority of current revenue while Neutron targets the medium-lift constellation market.',
    flagshipPrograms: [
      { name: 'Electron Small-Lift Launch Vehicle', domain: 'Orbital Launch', role: 'The world\'s most frequently launched commercial small orbital rocket, powered by 3D-printed electric-pump Rutherford engines.' },
      { name: 'Neutron Medium-Lift Reusable Rocket', domain: 'Medium Launch', role: 'Carbon-composite, Archimedes methalox-powered reusable launch vehicle targeting up to 13,000 kg to LEO.' },
      { name: 'HASTE Suborbital Testbed', domain: 'Hypersonic Defense', role: 'Electron derivative providing high-cadence hypersonic flight-test launches from Wallops, Virginia.' },
      { name: 'Photon / Pioneer Buses & Space Components', domain: 'Space Systems', role: 'Vertically integrated spacecraft manufacturing, solar cells, separation systems, and flight software.' },
    ],
    financialHighlights: [
      'Invests roughly 45% of annual revenue into R&D, by far the highest R&D intensity in the 12-prime peer group, driven by Neutron and Archimedes development.',
      'Negative GAAP net income and operating cash flow reflect peak non-recurring engineering (NRE) investment ahead of Neutron first flight.',
      'Space Systems backlog and Electron cadence provide an expanding gross-margin foundation while Neutron scales.',
    ],
    keyRisks: [
      'Schedule slippage, qualification anomalies, or maiden-flight risk on the Neutron launch vehicle and Archimedes engine.',
      'Intense launch-pricing competition from SpaceX Falcon 9 rideshare (Transporter/Bandwagon) and Starship.',
      'Cash burn during heavy development phases requiring disciplined liquidity management.',
    ],
    relatedCalculators: [
      { title: 'Launch Cost $/kg Calculator', href: '/calculators/launch-cost-per-kg/', note: 'Benchmark Electron dedicated small-lift economics against Falcon 9 rideshare.' },
      { title: 'Rocket Delta-V Calculator', href: '/calculators/rocket-delta-v/', note: 'Model Rutherford kerolox and Archimedes methalox stage Delta-V.' },
    ],
  },
};
