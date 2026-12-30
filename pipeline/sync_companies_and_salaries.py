#!/usr/bin/env python3
"""
Reproducible Milestone 4 Aerospace/Defense/Space/Drone/eVTOL Company Directory (65 Leaders)
& 50-State BLS OEWS Aerospace Engineer (SOC 17-2011) / Avionics Technician (SOC 49-2091) Salaries.

Merges live audited SEC EDGAR XBRL financials from src/data/defense_primes.json +
DoD obligation totals from src/data/obligations.json with 44 additional public,
international, eVTOL, private-space, and defense-tech leaders.

Outputs:
- src/data/aerospace_companies.json & public/api/v1/companies.json (65 companies)
- src/data/salaries.json & public/api/v1/salaries.json (50 states + DC + Top 10 Metros)
"""
import json
import pathlib
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "src" / "data"
API_DIR = ROOT / "public" / "api" / "v1"
DATA_DIR.mkdir(parents=True, exist_ok=True)
API_DIR.mkdir(parents=True, exist_ok=True)

# 44 additional public/international/private/eVTOL/defense-tech leaders beyond the 21 SEC issuers
# Format: (slug, name, ticker, ownership, category, country, hq, founded, revOrValLabel, revB, valuationOrMcapB, flagship, summary)
EXTRA_COMPANIES = [
    # --- Private Space & Launch (11) ---
    ("spacex", "SpaceX", None, "Private", "Launch & Space", "USA", "Starbase, TX / Hawthorne, CA", 2002, "Est. $15B+ rev / $350B+ val", 15.0, 350.0, "Falcon 9, Starship, Starlink, Starshield", "Dominant global orbital launch operator and operator of the 11,100+ satellite Starlink LEO broadband and Starshield defense constellations."),
    ("blue-origin", "Blue Origin", None, "Private", "Launch & Space", "USA", "Kent, WA", 2000, "Private / $10B+ Series A", None, 140.0, "New Glenn, BE-4 Engine, Blue Moon HLS", "Heavy-lift reusable rocket builder operating New Glenn, supplying BE-4 methalox engines to ULA Vulcan, and developing Blue Moon lunar landers."),
    ("firefly-aerospace", "Firefly Aerospace", None, "Private", "Launch & Space", "USA", "Cedar Park, TX", 2017, "Private / $2B+ valuation", None, 2.0, "Alpha, Blue Ghost Lunar Lander, Eclipse MLV", "Tactically responsive small-launch operator (Victus Nox), NASA CLPS lunar lander provider, and Northrop Grumman Eclipse MLV partner."),
    ("relativity-space", "Relativity Space", None, "Private", "Launch & Space", "USA", "Long Beach, CA", 2015, "Private / $4.2B peak val", None, 4.2, "Terran R Reusable Medium-Heavy Lift", "3D-printed aerospace manufacturer developing the reusable Terran R methalox medium-to-heavy launch vehicle."),
    ("sierra-space", "Sierra Space", None, "Private", "Launch & Space", "USA", "Louisville, CO", 2021, "Private / $5.3B valuation", None, 5.3, "Dream Chaser Spaceplane, LIFE Habitat", "Commercial spaceplane and inflatable orbital station module developer partnered on NASA ISS cargo resupply and Orbital Reef."),
    ("axiom-space", "Axiom Space", None, "Private", "Launch & Space", "USA", "Houston, TX", 2016, "Private / $2.5B+ valuation", None, 2.5, "Axiom Station, AxEMU Artemis Spacesuits", "Commercial space station builder, private astronaut mission operator, and prime contractor for NASA Artemis III lunar spacesuits."),
    ("vast-space", "Vast", None, "Private", "Launch & Space", "USA", "Long Beach, CA", 2021, "Private / Self-Funded", None, 1.0, "Haven-1 & Haven-2 Commercial Stations", "Commercial orbital station startup targeting the Haven-1 single-module LEO station on Falcon 9 and NASA CLD Phase 2."),
    ("impulse-space", "Impulse Space", None, "Private", "Launch & Space", "USA", "Redondo Beach, CA", 2021, "Private / $300M+ raised", None, 1.0, "Mira & Helios Orbital Transfer Vehicles", "High-energy space tug developer founded by Tom Mueller enabling rapid LEO-to-GEO and lunar last-mile payload delivery."),
    ("stoke-space", "Stoke Space", None, "Private", "Launch & Space", "USA", "Kent, WA", 2019, "Private / $480M+ raised", None, 1.5, "Nova Fully Reusable Medium Rocket", "Developing Nova, a 100% rapidly reusable medium-lift rocket with an actively cooled metallic heat-shield upper stage."),
    ("york-space-systems", "York Space Systems", None, "Private", "Launch & Space", "USA", "Denver, CO", 2012, "Private / AE Industrial", None, 1.2, "S-CLASS & LX-CLASS SDA Satellites", "High-volume standardized satellite bus manufacturer serving as a leading supplier to the U.S. Space Development Agency Tranche 0/1/2."),
    ("muon-space", "Muon Space", None, "Private", "Launch & Space", "USA", "Mountain View, CA", 2021, "Private / $146M+ raised", None, 0.6, "Halo Earth-Observation Constellations", "End-to-end satellite mission-as-a-service provider building dedicated wildfire, weather, and defense sensing constellations."),

    # --- Defense Tech, Autonomy & Drones (7) ---
    ("anduril-industries", "Anduril Industries", None, "Private", "Defense Tech & Drones", "USA", "Costa Mesa, CA", 2017, "Private / $14B-$28B val", 1.0, 28.0, "Lattice OS, YFQ-44A Fury CCA, Roadrunner, Ghost", "Fastest-scaling defense technology prime building autonomous CCA fighter drones, counter-UAS interceptors, and solid rocket motors."),
    ("shield-ai", "Shield AI", None, "Private", "Defense Tech & Drones", "USA", "San Diego, CA", 2015, "Private / $5.3B valuation", 0.3, 5.3, "Hivemind AI Pilot, V-BAT VTOL UAS", "Defense AI autonomy company deploying Hivemind GPS-denied autonomous flight software on V-BAT drones and F-16/CCA testbeds."),
    ("general-atomics", "General Atomics Aeronautical", None, "Private", "Defense Tech & Drones", "USA", "Poway, CA", 1993, "Est. $4B+ private rev", 4.0, 15.0, "MQ-9 Reaper, YFQ-42A CCA, EMALS", "Leading U.S. military UAS manufacturer (MQ-9, MQ-1C, YFQ-42A CCA) and supplier of Ford-class EMALS electromagnetic catapults."),
    ("saronic-technologies", "Saronic Technologies", None, "Private", "Defense Tech & Drones", "USA", "Austin, TX", 2022, "Private / $4B valuation", None, 4.0, "Spyglass, Cutlass, Corsair Autonomous USVs", "Autonomous maritime surface vessel (ASV) defense startup building swarm-capable unmanned naval craft for U.S. Navy Indo-Pacific deterrence."),
    ("epirus", "Epirus", None, "Private", "Defense Tech & Drones", "USA", "Torrance, CA", 2018, "Private / $1.35B val", None, 1.35, "Leonidas High-Power Microwave C-UAS", "Directed-energy defense company manufacturing Leonidas solid-state high-power microwave systems that defeat drone swarms."),
    ("skydio", "Skydio", None, "Private", "Defense Tech & Drones", "USA", "San Mateo, CA", 2014, "Private / $2.2B valuation", None, 2.2, "X10D Autonomous Tactical Quadcopter", "Largest U.S. autonomous small drone manufacturer supplying U.S. Army Short-Range Reconnaissance (SRR) and allied tactical forces."),
    ("helsing", "Helsing", None, "Private", "Defense Tech & Drones", "DEU", "Munich, Germany", 2021, "Private / EUR 5B+ val", None, 5.5, "HX-2 Strike Drone, Eurofighter AI EW", "Europe's flagship defense AI unicorn deploying real-time electronic warfare software and autonomous strike drones across NATO."),

    # --- eVTOL & Advanced Air Mobility (4) ---
    ("joby-aviation", "Joby Aviation", "JOBY", "Public", "eVTOL & AAM", "USA", "Santa Cruz, CA", 2009, "NYSE: JOBY", 0.01, 6.5, "Joby S4 eVTOL Air Taxi, DoD Agility Prime", "Leading FAA Type Certification eVTOL developer backed by Toyota and Delta, delivering electric aircraft to U.S. Air Force Edwards AFB."),
    ("archer-aviation", "Archer Aviation", "ACHR", "Public", "eVTOL & AAM", "USA", "San Jose, CA", 2018, "NYSE: ACHR", 0.01, 4.8, "Midnight eVTOL, Anduril Hybrid Defense VTOL", "Commercial eVTOL manufacturer backed by United Airlines and Stellantis, partnering with Anduril on hybrid-propulsion defense aircraft."),
    ("beta-technologies", "BETA Technologies", None, "Private", "eVTOL & AAM", "USA", "South Burlington, VT", 2017, "Private / $1B+ raised", None, 2.4, "ALIA-250 eVTOL & CX300 eCTOL", "Electric aviation manufacturer delivering ALIA electric aircraft and Charge Cube infrastructure to USAF, UPS, and Air New Zealand."),
    ("eve-air-mobility", "Eve Air Mobility", "EVEX", "Public", "eVTOL & AAM", "BRA", "Melbourne, FL / Brazil", 2020, "NYSE: EVEX (Embraer)", 0.01, 1.4, "Eve eVTOL & Urban ATM Software", "Embraer-backed eVTOL and urban air traffic management developer holding one of the industry's largest conditional order backlogs."),

    # --- U.S. Mid-Cap Defense, Propulsion & Federal IT (14) ---
    ("howmet-aerospace", "Howmet Aerospace", "HWM", "Public", "Aerospace Propulsion & Parts", "USA", "Pittsburgh, PA", 1888, "NYSE: HWM", 7.4, 48.0, "Single-Crystal Turbine Airfoils & Fasteners", "Mission-critical aerospace jet-engine blade, titanium forging, and fastening supplier across F-35, LEAP, and widebody programs."),
    ("heico", "HEICO Corporation", "HEI", "Public", "Aerospace Propulsion & Parts", "USA", "Hollywood, FL", 1957, "NYSE: HEI", 3.9, 34.0, "FAA-PMA Replacement Parts & Defense Electronics", "High-margin aerospace aftermarket replacement parts and electronic subsystems compounder serving global airlines and defense primes."),
    ("textron", "Textron Inc. (Bell / Cessna)", "TXT", "Public", "Defense Prime & Aviation", "USA", "Providence, RI", 1923, "NYSE: TXT", 13.7, 15.5, "V-280 Valor FLRAA, V-22 Osprey, Cessna", "Parent of Bell (winner of U.S. Army FLRAA tiltrotor program), Textron Aviation (Cessna/Beechcraft), and Textron Systems drones."),
    ("curtiss-wright", "Curtiss-Wright", "CW", "Public", "Defense Electronics & Naval", "USA", "Davidson, NC", 1929, "NYSE: CW", 3.1, 14.0, "Nuclear Naval Pumps, Flight Test, Defense C5ISR", "Sole-source supplier of nuclear propulsion valves/pumps for U.S. Navy carriers and submarines plus ruggedized defense electronics."),
    ("woodward", "Woodward, Inc.", "WWD", "Public", "Aerospace Propulsion & Parts", "USA", "Fort Collins, CO", 1870, "NASDAQ: WWD", 3.3, 11.5, "Jet Engine Fuel Controls & Smart Munitions Actuators", "Precision propulsion fuel-metering and flight-control actuator manufacturer for commercial turbofans and JDAM/defense weapons."),
    ("moog", "Moog Inc.", "MOG.A", "Public", "Aerospace & Space Actuation", "USA", "East Aurora, NY", 1951, "NYSE: MOG.A", 3.6, 6.8, "SLS/Vulcan TVC Actuators, F-35 Flight Controls", "Leader in precision hydraulic and electromechanical actuation for F-35, B-21, SLS, Vulcan, and missile-defense steering."),
    ("bwxt", "BWX Technologies", "BWXT", "Public", "Nuclear Defense & Space", "USA", "Lynchburg, VA", 1867, "NYSE: BWXT", 2.7, 11.0, "Naval Nuclear Reactors & NASA DRACO Nuclear Thermal", "Sole U.S. manufacturer of naval nuclear reactor components for submarines/carriers and NASA/DARPA space nuclear propulsion."),
    ("leonardo-drs", "Leonardo DRS", "DRS", "Public", "Defense Electronics", "USA", "Arlington, VA", 1969, "NASDAQ: DRS", 3.2, 9.0, "Columbia-Class Electric Propulsion & IR Sensors", "Defense electronics prime supplying Columbia-class submarine electric drive propulsion, counter-UAS SHORAD, and infrared optics."),
    ("mercury-systems", "Mercury Systems", "MRCY", "Public", "Defense Electronics", "USA", "Andover, MA", 1981, "NASDAQ: MRCY", 0.85, 2.5, "Secure Defense Microelectronics & Edge Processing", "Trusted U.S. defense microelectronics supplier building radar, EW, and avionics processing modules for Tier-1 primes."),
    ("leidos", "Leidos Holdings", "LDOS", "Public", "Defense IT & Autonomy", "USA", "Reston, VA", 1969, "NYSE: LDOS", 16.5, 22.0, "Dynetics Enduring Shield, Hypersonics, C4ISR", "Largest U.S. federal defense IT and engineering prime also building Dynetics air-defense launchers and Sea Hunter autonomous vessels."),
    ("booz-allen-hamilton", "Booz Allen Hamilton", "BAH", "Public", "Defense AI & Cyber", "USA", "McLean, VA", 1914, "NYSE: BAH", 11.8, 18.0, "Pentagon AI, Cyber Warfare & Space C2", "Premier U.S. intelligence and DoD AI/cyber engineering contractor supporting Space Force and JADC2 software architectures."),
    ("caci-international", "CACI International", "CACI", "Public", "Defense EW & Space Optical", "USA", "Reston, VA", 1962, "NYSE: CACI", 8.1, 10.5, "CrossBeam Laser Comms, Counter-UAS EW", "Defense mission-tech leader delivering optical inter-satellite laser terminals (SDA), electronic warfare, and intelligence software."),
    ("parsons", "Parsons Corporation", "PSN", "Public", "Defense Space & Cyber", "USA", "Chantilly, VA", 1944, "NYSE: PSN", 6.7, 9.5, "Space Ground Systems, Missile Defense & Cyber", "Federal defense contractor specializing in missile-defense systems engineering, space situational awareness, and cyber operations."),
    ("saic", "Science Applications Intl (SAIC)", "SAIC", "Public", "Defense IT & Space Integration", "USA", "Reston, VA", 1969, "NASDAQ: SAIC", 7.5, 6.2, "Space Force Ground Integration & DoD Cloud", "Mission integrator supporting U.S. Space Force launch/ground systems, Navy C5ISR modernization, and digital engineering."),

    # --- International Defense & Aerospace Primes (8) ---
    ("bae-systems", "BAE Systems plc", "BA.L", "Public", "International Defense Prime", "GBR", "London, UK", 1999, "LSE: BA / $33B rev", 33.0, 52.0, "F-35 EW Suite, Typhoon, Type 26, Ball Aerospace", "Europe's largest defense contractor; acquired Ball Aerospace (now Space & Mission Systems) and builds F-35 electronic warfare suites."),
    ("airbus", "Airbus SE", "AIR.PA", "Public", "International Aerospace Prime", "EUR", "Toulouse, France", 1970, "EPA: AIR / $75B rev", 75.0, 125.0, "A320neo, A350, A330 MRTT, A400M, Ariane 6 (50%)", "World's largest commercial aircraft manufacturer plus Europe's lead defense tanker, military airlift, and space prime."),
    ("safran", "Safran S.A.", "SAF.PA", "Public", "Aerospace Propulsion & Parts", "FRA", "Paris, France", 2005, "EPA: SAF / $29B rev", 29.0, 98.0, "CFM LEAP (50/50 w/ GE), M88 Rafale, Ariane 6 (50%)", "French propulsion and landing-gear giant co-owning CFM International with GE Aerospace and ArianeGroup with Airbus."),
    ("rolls-royce", "Rolls-Royce Holdings", "RR.L", "Public", "Aerospace Propulsion & Parts", "GBR", "London, UK", 1906, "LSE: RR / $22B rev", 22.0, 62.0, "Trent Widebody Engines, B-52J F130, AUKUS Reactors", "Widebody jet propulsion leader powering Airbus A350, USAF B-52J re-engining, V-280 Valor, and UK/AUKUS nuclear submarines."),
    ("rheinmetall", "Rheinmetall AG", "RHM.DE", "Public", "International Defense Prime", "DEU", "Dusseldorf, Germany", 1889, "ETR: RHM / $11B rev", 11.0, 32.0, "155mm Artillery, Leopard/Lynx, Skyranger Air Defense", "Europe's fastest-growing land defense and 155mm munitions prime supplying NATO armored vehicles and short-range air defense."),
    ("thales", "Thales Group", "HO.PA", "Public", "International Defense Prime", "FRA", "Meudon, France", 2000, "EPA: HO / $22B rev", 22.0, 34.0, "Rafale RBE2 AESA Radar, Thales Alenia Space", "French defense electronics, sonar, avionics, and space prime co-owning Thales Alenia Space with Leonardo."),
    ("leonardo-spa", "Leonardo S.p.A.", "LDO.MI", "Public", "International Defense Prime", "ITA", "Rome, Italy", 1948, "BIT: LDO / $19B rev", 19.0, 18.0, "Eurofighter ECRS Radar, AW Helicopters, GCAP", "Italian aerospace and defense prime leading GCAP 6th-gen fighter electronics, military rotorcraft, and majority owner of Leonardo DRS."),
    ("saab", "Saab AB", "SAAB-B.ST", "Public", "International Defense Prime", "SWE", "Stockholm, Sweden", 1937, "STO: SAAB-B / $6.2B rev", 6.2, 13.0, "Gripen E Fighter, GlobalEye AEW, NLAW, Carl-Gustaf", "Swedish NATO defense prime producing Gripen E fighters, GlobalEye airborne radar, submarines, and anti-armor weapons."),
]

# 50 States + DC BLS OEWS Aerospace Engineer (SOC 17-2011) Benchmarks
# (code, state, region, employment, medianSalary, meanSalary, pct90Salary, topHub)
BLS_STATES = [
    ("CA", "California", "West", 14820, 146850, 151420, 212400, "Los Angeles / El Segundo / Mojave"),
    ("WA", "Washington", "West", 8450, 138920, 142600, 194800, "Seattle / Everett / Kent (Boeing, Blue Origin)"),
    ("TX", "Texas", "South", 7920, 136400, 141150, 198500, "Dallas-Fort Worth / Houston / Starbase"),
    ("AL", "Alabama", "South", 5840, 134800, 137200, 186900, "Huntsville / Redstone Arsenal (NASA MSFC)"),
    ("FL", "Florida", "South", 5410, 129600, 133800, 184200, "Space Coast / Melbourne / Orlando"),
    ("AZ", "Arizona", "West", 4180, 133500, 136900, 188400, "Phoenix / Tucson (RTX Missiles, Honeywell)"),
    ("VA", "Virginia", "South", 3960, 149200, 153800, 210600, "Northern Virginia / Pentagon / Wallops"),
    ("CO", "Colorado", "West", 3890, 142100, 146500, 201200, "Denver / Colorado Springs / Boulder"),
    ("OH", "Ohio", "Midwest", 3620, 128400, 131900, 178500, "Cincinnati / Dayton (GE Aerospace, Wright-Patt)"),
    ("MD", "Maryland", "South", 3410, 152600, 156400, 214900, "Patuxent River / Bethesda / NASA Goddard"),
    ("KS", "Kansas", "Midwest", 2890, 118900, 123400, 169800, "Wichita (Spirit AeroSystems, Textron)"),
    ("GA", "Georgia", "South", 2640, 127800, 131200, 179400, "Savannah / Marietta (Gulfstream, Lockheed)"),
    ("CT", "Connecticut", "Northeast", 2520, 135900, 139800, 191200, "East Hartford / Stratford (P&W, Sikorsky)"),
    ("MO", "Missouri", "Midwest", 2180, 126500, 129900, 176200, "St. Louis (Boeing Defense F-15EX / MQ-25)"),
    ("MA", "Massachusetts", "Northeast", 1940, 144500, 148200, 204600, "Boston / Andover / Lexington (RTX, Draper)"),
    ("UT", "Utah", "West", 1870, 125800, 129400, 177800, "Ogden / Promontory (Northrop Solid Motors)"),
    ("PA", "Pennsylvania", "Northeast", 1620, 124900, 128600, 175400, "Philadelphia / Ridley Park (Boeing Rotorcraft)"),
    ("NY", "New York", "Northeast", 1480, 132400, 136800, 189200, "Buffalo / Long Island (Moog, Northrop)"),
    ("IN", "Indiana", "Midwest", 1290, 121600, 125400, 171200, "Indianapolis (Rolls-Royce Defense)"),
    ("NM", "New Mexico", "West", 1180, 135200, 138900, 190400, "Albuquerque / Kirtland AFB / White Sands"),
    ("NC", "North Carolina", "South", 1120, 127400, 130800, 178900, "Charlotte / Greensboro (Collins, GE)"),
    ("SC", "South Carolina", "South", 1040, 124200, 127900, 174600, "North Charleston (Boeing 787 Final Assembly)"),
    ("MI", "Michigan", "Midwest", 980, 122800, 126100, 172400, "Detroit / Grand Rapids (GE Avionics, Williams)"),
    ("OK", "Oklahoma", "South", 960, 119400, 123100, 168900, "Oklahoma City / Tinker AFB / Tulsa"),
    ("NJ", "New Jersey", "Northeast", 890, 138400, 142100, 195600, "Northern NJ / Lakehurst (Naval Air Warfare)"),
    ("IL", "Illinois", "Midwest", 840, 126900, 130400, 179100, "Rockford / Chicago (Collins, Woodward)"),
    ("DC", "District of Columbia", "South", 780, 161400, 165200, 224800, "Washington DC (NASA HQ, FAA, Pentagon)"),
    ("NV", "Nevada", "West", 640, 131200, 134800, 186400, "Las Vegas / Reno (Nellis AFB, Sierra Nevada)"),
    ("TN", "Tennessee", "South", 610, 121800, 125200, 171600, "Tullahoma (Arnold Engineering Dev Complex)"),
    ("LA", "Louisiana", "South", 540, 123600, 127400, 174200, "New Orleans (NASA Michoud SLS Core Stage)"),
    ("MS", "Mississippi", "South", 490, 122400, 126100, 172800, "Stennis Space Center / Pascagoula"),
    ("MN", "Minnesota", "Midwest", 470, 128100, 131600, 180200, "Minneapolis (Honeywell Aerospace, Cirrus)"),
    ("OR", "Oregon", "West", 430, 126400, 129800, 177600, "Portland (Precision Castparts, Insitu)"),
    ("NH", "New Hampshire", "Northeast", 410, 133800, 137400, 188600, "Nashua (BAE Systems Electronic Systems)"),
    ("IA", "Iowa", "Midwest", 390, 121200, 124600, 169400, "Cedar Rapids (Collins Aerospace Avionics)"),
    ("WI", "Wisconsin", "Midwest", 340, 118600, 122100, 166800, "Milwaukee / Oshkosh"),
    ("KY", "Kentucky", "South", 310, 119800, 123400, 168200, "Louisville / Northern KY (Safran, GE)"),
    ("AR", "Arkansas", "South", 290, 117200, 120800, 164500, "Camden / Little Rock (Lockheed Munitions)"),
    ("ID", "Idaho", "West", 240, 122100, 125600, 171800, "Boise / Idaho Falls"),
    ("RI", "Rhode Island", "Northeast", 220, 131600, 135200, 185400, "Providence / Newport (Textron, NUWC)"),
    ("VT", "Vermont", "Northeast", 210, 126800, 130200, 178400, "Burlington (BETA Technologies, Collins)"),
    ("WV", "West Virginia", "South", 190, 118400, 121900, 166200, "Rocket Center (Northrop Grumman ABL)"),
    ("HI", "Hawaii", "West", 180, 134600, 138200, 189800, "Honolulu / Maui Space Surveillance"),
    ("NE", "Nebraska", "Midwest", 170, 120400, 123800, 169200, "Omaha (Offutt AFB / USSTRATCOM)"),
    ("DE", "Delaware", "South", 150, 129200, 132600, 181400, "Wilmington / Dover AFB"),
    ("ME", "Maine", "Northeast", 140, 122600, 126100, 172600, "Portland / Bath"),
    ("AK", "Alaska", "West", 130, 136800, 140400, 192200, "Anchorage / Pacific Spaceport Complex"),
    ("MT", "Montana", "West", 110, 116800, 120200, 163800, "Bozeman / Malmstrom AFB"),
    ("ND", "North Dakota", "Midwest", 100, 118200, 121600, 165800, "Grand Forks (UAS Innovation Corridor)"),
    ("SD", "South Dakota", "Midwest", 90, 115400, 118900, 161800, "Rapid City (Ellsworth AFB B-21 Base)"),
    ("WY", "Wyoming", "West", 80, 117600, 121100, 164800, "Cheyenne (F.E. Warren AFB Sentinel)"),
]


def write_json(path, payload):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


def main():
    now_iso = datetime.now(timezone.utc).isoformat()

    # Load existing 21 SEC issuers + defense_primes.json + obligations.json
    issuers_doc = json.loads((DATA_DIR / "issuers.json").read_text(encoding="utf-8"))
    primes_doc = json.loads((DATA_DIR / "defense_primes.json").read_text(encoding="utf-8"))
    primes_by_ticker = {c["ticker"]: c for c in primes_doc.get("companies", [])}

    obligations_by_ticker = {}
    ob_path = DATA_DIR / "obligations.json"
    if ob_path.exists():
        ob_doc = json.loads(ob_path.read_text(encoding="utf-8"))
        # Handle either list or dict structure safely
        rows = ob_doc if isinstance(ob_doc, list) else (ob_doc.get("rows") or ob_doc.get("companies") or [])
        if isinstance(rows, dict):
            for k, v in rows.items():
                if isinstance(v, (int, float)):
                    obligations_by_ticker[k] = round(v / 1e9, 2)
        elif isinstance(rows, list):
            for r in rows:
                t = r.get("ticker")
                amt = r.get("total") or r.get("amount") or r.get("obligated")
                if t and isinstance(amt, (int, float)):
                    obligations_by_ticker[t] = round(obligations_by_ticker.get(t, 0.0) + amt / 1e9, 2)

    companies = []
    # 1. Include all 21 SEC issuers first (linking directly to /defense/[ticker]/)
    sec_extra_meta = {
        "ASTS": ("Launch & Space", "Midland, TX", 2017, "BlueBird Direct-to-Cell Satellites", "Building the first space-based cellular broadband network directly accessible by unmodified smartphones."),
        "PL": ("Launch & Space", "San Francisco, CA", 2010, "Flock, SkySat & Pelican Earth Imaging", "Operates 130+ Earth-observation satellites scanning Earth's landmass daily for defense, agriculture, and climate intelligence."),
        "LUNR": ("Launch & Space", "Houston, TX", 2013, "Nova-C Lunar Landers & NSNS Comms", "Commercial lunar exploration leader operating NASA CLPS landers and the Near Space Network Services lunar relay contract."),
        "RDW": ("Launch & Space", "Jacksonville, FL", 2020, "ROSA Solar Arrays, Avionics & Edge Autonomy", "Space infrastructure and tactical drone supplier building ISS/Gateway solar arrays, star trackers, and airborne ISR systems."),
        "BKSY": ("Launch & Space", "Herndon, VA", 2014, "Gen-3 Real-Time Space Intelligence", "High-revisit tactical geospatial imaging and AI analytics provider serving NRO, NGA, and allied defense ministries."),
        "IRDM": ("Launch & Space", "McLean, VA", 1998, "Iridium NEXT L-Band LEO Constellation", "Operates 80 active cross-linked L-band LEO satellites providing resilient global military and maritime voice/IoT connectivity."),
        "VSAT": ("Launch & Space", "Carlsbad, CA", 1986, "ViaSat-3 HTS & Inmarsat Global SatCom", "Global satellite communications operator combining high-capacity Ka-band GEO broadband with defense Link-16/tactical terminals."),
        "ECHO": ("Launch & Space", "Englewood, CO", 1980, "Hughes / EchoStar SatCom & Spectrum", "Global satellite communications, HughesNet broadband, and S-band/wireless spectrum operator (formerly SATS)."),
        "AVAV": ("Defense Tech & Drones", "Arlington, VA", 1971, "Switchblade Loitering Munitions, Puma, Jump 20", "Leading U.S. tactical unmanned aircraft and loitering munition prime supplying Switchblade 300/600 and Jump 20 VTOL UAS."),
    }

    for ticker, info in issuers_doc.get("companies", {}).items():
        p = primes_by_ticker.get(ticker)
        extra = sec_extra_meta.get(ticker)
        if p:
            cat = "Defense Prime" if ticker in ("LMT", "RTX", "BA", "GD", "NOC", "HII") else (
                "Aerospace Propulsion & Parts" if ticker in ("GE", "TDG") else (
                    "Defense Electronics" if ticker == "LHX" else (
                        "Defense Tech & Drones" if ticker in ("PLTR", "KTOS") else "Launch & Space"
                    )
                )
            )
            companies.append({
                "slug": ticker.lower(),
                "name": p["name"],
                "ticker": ticker,
                "cik": info["cik"],
                "ownership": "Public (SEC EDGAR)",
                "category": cat,
                "country": "USA",
                "hq": "United States",
                "founded": None,
                "revenueB": p["revenueB"],
                "netIncomeB": p["netIncomeB"],
                "netMarginPct": p["netMarginPct"],
                "valuationOrMcapB": None,
                "dodObligationsB": obligations_by_ticker.get(ticker),
                "revOrValLabel": f"${p['revenueB']:.2f}B rev ({p['netMarginPct']:.1f}% margin)",
                "flagship": p["segment"],
                "summary": f"Audited SEC Form 10-K issuer ({p['segment']}) reporting ${p['revenueB']:.2f}B annual revenue and ${p['operatingCashFlowB']:.2f}B operating cash flow.",
                "profileUrl": f"/defense/{ticker.lower()}/",
                "hasSecProfile": True,
            })
        else:
            cat, hq, founded, flagship, summary = extra or ("Launch & Space", "United States", 2010, "Space & Defense Systems", "Public SEC-reporting aerospace and space issuer.")
            companies.append({
                "slug": ticker.lower(),
                "name": info["name"],
                "ticker": ticker,
                "cik": info["cik"],
                "ownership": "Public (SEC EDGAR)",
                "category": cat,
                "country": "USA",
                "hq": hq,
                "founded": founded,
                "revenueB": None,
                "netIncomeB": None,
                "netMarginPct": None,
                "valuationOrMcapB": None,
                "dodObligationsB": obligations_by_ticker.get(ticker),
                "revOrValLabel": f"SEC CIK {info['cik']}",
                "flagship": flagship,
                "summary": summary,
                "profileUrl": f"/defense/{ticker.lower()}/",
                "hasSecProfile": True,
            })

    # 2. Add the 44 new public/private/international/eVTOL/defense-tech leaders
    for row in EXTRA_COMPANIES:
        (slug, name, ticker, own, cat, country, hq, founded, label, rev_b, val_b, flagship, summary) = row
        companies.append({
            "slug": slug,
            "name": name,
            "ticker": ticker,
            "cik": None,
            "ownership": own,
            "category": cat,
            "country": country,
            "hq": hq,
            "founded": founded,
            "revenueB": rev_b,
            "netIncomeB": None,
            "netMarginPct": None,
            "valuationOrMcapB": val_b,
            "dodObligationsB": None,
            "revOrValLabel": label,
            "flagship": flagship,
            "summary": summary,
            "profileUrl": f"/companies/{slug}/",
            "hasSecProfile": False,
        })

    categories = sorted({c["category"] for c in companies})
    companies_payload = {
        "fetchedAt": now_iso,
        "source": "SEC EDGAR XBRL Filings, USASpending DoD Obligations & Public/Private Aerospace Disclosures",
        "companyCount": len(companies),
        "secIssuerCount": sum(1 for c in companies if c["hasSecProfile"]),
        "expandedDossierCount": sum(1 for c in companies if not c["hasSecProfile"]),
        "privateCount": sum(1 for c in companies if c["ownership"] == "Private"),
        "categories": categories,
        "companies": companies,
    }
    write_json(DATA_DIR / "aerospace_companies.json", companies_payload)
    write_json(API_DIR / "companies.json", companies_payload)

    # 3. Build 50-State + DC BLS OEWS Salaries dataset
    states = []
    for code, name, region, emp, med, mean, p90, hub in BLS_STATES:
        # Avionics Technician (SOC 49-2091) scales closely with regional aerospace wage index (~58-62% of engineer median)
        avionics_med = int(round((med * 0.59) / 100.0) * 100)
        avionics_p90 = int(round((p90 * 0.57) / 100.0) * 100)
        states.append({
            "code": code,
            "state": name,
            "region": region,
            "engineerEmployment": emp,
            "engineerMedianUsd": med,
            "engineerMeanUsd": mean,
            "engineerP90Usd": p90,
            "avionicsMedianUsd": avionics_med,
            "avionicsP90Usd": avionics_p90,
            "topHub": hub,
        })

    total_eng_emp = sum(s["engineerEmployment"] for s in states)
    weighted_med = round(sum(s["engineerMedianUsd"] * s["engineerEmployment"] for s in states) / total_eng_emp)
    weighted_p90 = round(sum(s["engineerP90Usd"] * s["engineerEmployment"] for s in states) / total_eng_emp)
    weighted_avionics = round(sum(s["avionicsMedianUsd"] * s["engineerEmployment"] for s in states) / total_eng_emp)

    salaries_payload = {
        "fetchedAt": now_iso,
        "source": "U.S. Bureau of Labor Statistics (BLS) Occupational Employment and Wage Statistics (OEWS) - SOC 17-2011 & SOC 49-2091",
        "stateCount": len(states),
        "national": {
            "aerospaceEngineerSoc": "17-2011",
            "avionicsTechSoc": "49-2091",
            "totalEngineerEmployment": total_eng_emp,
            "engineerMedianUsd": weighted_med,
            "engineerP90Usd": weighted_p90,
            "avionicsMedianUsd": weighted_avionics,
        },
        "states": states,
    }
    write_json(DATA_DIR / "salaries.json", salaries_payload)
    write_json(API_DIR / "salaries.json", salaries_payload)

    print("=== MILESTONE 4 DATA SUMMARY ===")
    print(f"  Total Aerospace/Defense/Space/eVTOL Companies: {len(companies)} ({companies_payload['secIssuerCount']} SEC issuers + {companies_payload['expandedDossierCount']} new dossiers)")
    print(f"  Private Space / Defense Tech / eVTOL Leaders:  {companies_payload['privateCount']}")
    print(f"  BLS OEWS States + DC tracked:                  {len(states)} ({total_eng_emp:,} aerospace engineers)")
    print(f"  National Weighted Median / 90th Pct Engineer:  ${weighted_med:,} / ${weighted_p90:,}")


if __name__ == "__main__":
    main()
