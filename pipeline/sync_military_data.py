#!/usr/bin/env python3
"""
Reproducible Milestone 3 Military Aircraft (Top 60 Systems) & Global Defense Budgets
(Top 50 Countries + U.S. DoD FY2020-FY2027 + Global Carrier / U.S. Navy Fleet) generator.

Primary-source references:
- U.S. DoD Comptroller National Defense Budget Estimates (Green Book) & SAR disclosures
- SIPRI Military Expenditure Database & NATO Defence Expenditure Reports
- U.S. Naval Vessel Register (NVR) & allied defense ministries

Outputs:
- src/data/military_aircraft.json & public/api/v1/military-aircraft.json (60 systems)
- src/data/defense_budgets.json & public/api/v1/defense-budgets.json (50 nations + DoD + Navy)
"""
import json
import pathlib
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "src" / "data"
API_DIR = ROOT / "public" / "api" / "v1"
DATA_DIR.mkdir(parents=True, exist_ok=True)
API_DIR.mkdir(parents=True, exist_ok=True)

# Format: (slug, name, category, role, prime, ticker, branch, country, unitCostM, fleetCount, rangeKm, maxSpeed, propulsion, firstFlight, notes)
RAW_SYSTEMS = [
    # --- Fighters & Attack (14) ---
    ("f-35-lightning-ii", "F-35 Lightning II (A/B/C)", "Fighter", "5th-Gen Stealth Multirole Fighter", "Lockheed Martin", "LMT", "USAF / USN / USMC / Allies", "USA", 82.5, 1100, 2220, "Mach 1.6", "1x P&W F135-PW-100/600", 2006, "Largest Western defense aerospace program across 19 allied operators in CTOL, STOVL, and carrier variants."),
    ("f-22-raptor", "F-22 Raptor", "Fighter", "5th-Gen Air Superiority Stealth Fighter", "Lockheed Martin", "LMT", "U.S. Air Force", "USA", 143.0, 183, 2960, "Mach 2.25", "2x P&W F119-PW-100", 1997, "Premier twin-engine supercruise air-dominance fighter with thrust vectoring and internal weapons bays."),
    ("f-15ex-eagle-ii", "F-15EX Eagle II", "Fighter", "4.5-Gen Heavy Multirole / Missile Truck", "Boeing", "BA", "U.S. Air Force", "USA", 94.0, 35, 3900, "Mach 2.5", "2x GE F110-GE-129", 2021, "Modernized fly-by-wire Eagle carrying up to 29,500 lb of ordnance and EPAWSS electronic warfare suite."),
    ("f-15e-strike-eagle", "F-15E Strike Eagle", "Fighter", "Deep-Strike All-Weather Fighter", "Boeing", "BA", "U.S. Air Force / Allies", "USA", 68.0, 218, 3900, "Mach 2.5", "2x P&W F100-PW-229", 1986, "Long-range twin-engine strike fighter backbone for USAF, Israel, Saudi Arabia, South Korea, and Qatar."),
    ("f-16v-fighting-falcon", "F-16V Fighting Falcon (Block 70/72)", "Fighter", "4.5-Gen Light Multirole Fighter", "Lockheed Martin", "LMT", "USAF / 25+ Allied Air Forces", "USA", 64.0, 2100, 4220, "Mach 2.05", "1x GE F110 or P&W F100", 1974, "World's most numerous active Western fighter upgraded with Northrop Grumman AN/APG-83 SABR AESA radar."),
    ("fa-18ef-super-hornet", "F/A-18E/F Super Hornet", "Fighter", "Carrier-Based Multirole Strike Fighter", "Boeing", "BA", "U.S. Navy / RAAF / Kuwait", "USA", 70.5, 550, 2346, "Mach 1.8", "2x GE F414-GE-400", 1995, "Backbone of U.S. Navy carrier air wings receiving Block III avionics and 10,000-hour airframe life upgrades."),
    ("ea-18g-growler", "EA-18G Growler", "Electronic Warfare", "Carrier-Based Airborne Electronic Attack", "Boeing / Northrop Grumman", "BA", "U.S. Navy / RAAF", "USA", 78.0, 160, 2346, "Mach 1.8", "2x GE F414-GE-400", 2006, "Dedicated suppression of enemy air defenses (SEAD) and Next Generation Jammer (NGJ) escort platform."),
    ("a-10c-thunderbolt-ii", "A-10C Thunderbolt II", "Attack", "Close Air Support Attack Aircraft", "Fairchild Republic / Boeing", "BA", "U.S. Air Force", "USA", 22.0, 190, 1280, "Mach 0.56", "2x GE TF34-GE-100A", 1972, "Armored titanium-bathtub CAS platform built around the 30mm GAU-8/A Avenger rotary cannon, gradually retiring."),
    ("eurofighter-typhoon", "Eurofighter Typhoon", "Fighter", "4.5-Gen Twin-Engine Air Superiority Fighter", "Airbus / BAE / Leonardo", None, "UK / Germany / Italy / Spain / Export", "EUR", 110.0, 590, 2900, "Mach 2.0", "2x Eurojet EJ200", 1994, "Core European NATO air-defense fighter undergoing ECRS Mk2 AESA radar and electronic warfare modernization."),
    ("dassault-rafale", "Dassault Rafale (F4)", "Fighter", "4.5-Gen Omnirole Land & Carrier Fighter", "Dassault Aviation", None, "France / India / Egypt / UAE / Greece", "FRA", 105.0, 290, 3700, "Mach 1.8", "2x Safran M88-2", 1986, "French nuclear-capable omnirole fighter operating from Charles de Gaulle carrier and major export fleets."),
    ("saab-gripen-e", "Saab JAS 39E/F Gripen", "Fighter", "4.5-Gen Dispersed-Base Multirole Fighter", "Saab", None, "Sweden / Brazil / NATO Allies", "SWE", 85.0, 270, 3200, "Mach 2.0", "1x GE F414G", 1988, "Low-operating-cost NATO fighter engineered for austere highway-strip operations and rapid 10-minute turnarounds."),
    ("kf-21-boramae", "KAI KF-21 Boramae", "Fighter", "4.5-Gen Low-Observable Multirole Fighter", "Korea Aerospace Industries", None, "Republic of Korea Air Force", "KOR", 83.0, 20, 2900, "Mach 1.81", "2x GE F414-GE-400K", 2022, "South Korea's indigenous low-observable twin-engine fighter entering initial production for ROKAF."),
    ("f-2-viper-zero", "Mitsubishi F-2", "Fighter", "Maritime Strike & Air Defense Fighter", "Mitsubishi Heavy Industries / Lockheed", "LMT", "Japan Air Self-Defense Force", "JPN", 108.0, 91, 4000, "Mach 2.0", "1x GE F110-IHI-129", 1995, "Enlarged composite-wing Japanese fighter specialized for anti-ship missile strike and air defense."),
    ("av-8b-harrier-ii", "AV-8B Harrier II Plus", "Attack", "STOVL Amphibious Attack Aircraft", "Boeing / BAE Systems", "BA", "USMC / Italy / Spain", "USA", 38.0, 95, 2200, "Mach 0.89", "1x Rolls-Royce F402", 1978, "Legacy vertical/short takeoff attack jet operated from amphibious assault ships, transitioning to F-35B."),

    # --- Strategic Bombers (4) ---
    ("b-21-raider", "B-21 Raider", "Bomber", "6th-Gen Penetrating Stealth Strategic Bomber", "Northrop Grumman", "NOC", "U.S. Air Force", "USA", 750.0, 6, 9500, "High Subsonic", "2x P&W Embedded Turbofans", 2023, "Next-generation nuclear and conventional stealth bomber in low-rate initial production; USAF plans 100+ aircraft."),
    ("b-2-spirit", "B-2 Spirit", "Bomber", "Flying-Wing Stealth Strategic Bomber", "Northrop Grumman", "NOC", "U.S. Air Force", "USA", 2100.0, 19, 11100, "Mach 0.95", "4x GE F118-GE-100", 1989, "Only active heavy penetrating stealth bomber capable of delivering GBU-57 Massive Ordnance Penetrator and B61 nuclear bombs."),
    ("b-52j-stratofortress", "B-52H/J Stratofortress", "Bomber", "Long-Range Standoff Strategic Bomber", "Boeing", "BA", "U.S. Air Force", "USA", 95.0, 76, 14200, "Mach 0.86", "8x Rolls-Royce F130 (B-52J)", 1952, "Re-engined with F130 turbofans and AESA radar to carry LRSO nuclear cruise missiles and hypersonics past 2050."),
    ("b-1b-lancer", "B-1B Lancer", "Bomber", "Supersonic Variable-Sweep Heavy Bomber", "Rockwell / Boeing", "BA", "U.S. Air Force", "USA", 317.0, 45, 9400, "Mach 1.25", "4x GE F101-GE-102", 1974, "High-payload conventional bomber carrying up to 24 JASSM-ER or LRASM standoff missiles until B-21 replacement."),

    # --- Tankers & Strategic Airlift (8) ---
    ("kc-46a-pegasus", "KC-46A Pegasus", "Tanker", "Next-Gen Aerial Refueling & Cargo Tanker", "Boeing", "BA", "U.S. Air Force / JASDF / Israel", "USA", 175.0, 95, 11830, "Mach 0.86", "2x P&W PW4062", 2014, "767-derived aerial refueling tanker equipped with boom, wing drogue pods, and hardened defense avionics."),
    ("kc-135-stratotanker", "KC-135R/T Stratotanker", "Tanker", "Strategic Aerial Refueling Tanker", "Boeing", "BA", "U.S. Air Force / Allies", "USA", 55.0, 380, 11000, "Mach 0.85", "4x CFM56 (F108)", 1956, "Workhorse backbone of U.S. Air Mobility Command global aerial refueling operations."),
    ("a330-mrtt", "Airbus A330 MRTT", "Tanker", "Multi-Role Tanker Transport", "Airbus Defence and Space", None, "UK / France / NATO / Australia / UAE", "EUR", 240.0, 62, 14800, "Mach 0.86", "2x Rolls-Royce Trent 772B", 2007, "Leading non-U.S. allied strategic tanker carrying 111 metric tons of fuel without auxiliary cabin tanks."),
    ("c-17-globemaster-iii", "C-17 Globemaster III", "Airlift", "Strategic & Tactical Heavy Airlifter", "Boeing", "BA", "USAF / UK / Australia / Canada / India", "USA", 225.0, 275, 4480, "Mach 0.77", "4x P&W F117-PW-100", 1991, "Global rapid-deployment airlifter capable of hauling 77.5 tons (one M1 Abrams) into 3,500 ft austere runways."),
    ("c-130j-super-hercules", "C-130J Super Hercules", "Airlift", "Tactical Turboprop Airlifter & Special Ops", "Lockheed Martin", "LMT", "USAF / USMC / 20+ Nations", "USA", 80.0, 540, 3334, "362 kt", "4x Rolls-Royce AE 2100D3", 1996, "Indispensable tactical transport, aerial refueler (KC-130J), and AC-130J Ghostrider gunship platform."),
    ("c-5m-super-galaxy", "C-5M Super Galaxy", "Airlift", "Outsize Strategic Heavy Airlifter", "Lockheed Martin", "LMT", "U.S. Air Force", "USA", 180.0, 52, 8900, "Mach 0.77", "4x GE CF6-80C2 (F138)", 1968, "Largest aircraft in the USAF inventory, capable of intercontinental transport of 127.5 tons of outsize cargo."),
    ("a400m-atlas", "Airbus A400M Atlas", "Airlift", "Tactical & Strategic Turboprop Airlifter", "Airbus Defence and Space", None, "Germany / France / UK / Spain / Turkey", "EUR", 160.0, 130, 6400, "Mach 0.72", "4x Europrop TP400-D6", 2009, "European four-engine heavy turboprop bridging C-130J tactical strips and C-17 strategic payload."),
    ("c-2-greyhound-cmv-22", "CMV-22B Osprey (COD)", "Airlift", "Carrier Onboard Delivery Tiltrotor", "Bell / Boeing", "BA", "U.S. Navy", "USA", 90.0, 38, 2130, "275 kt", "2x Rolls-Royce T406", 2019, "Replaces the C-2A Greyhound to deliver F-35C F135 engine power modules directly to deployed aircraft carriers."),

    # --- ISR, AEW&C & Maritime Patrol (8) ---
    ("e-2d-advanced-hawkeye", "E-2D Advanced Hawkeye", "AEW&C", "Carrier-Based Airborne Early Warning", "Northrop Grumman", "NOC", "U.S. Navy / JASDF / France", "USA", 230.0, 70, 2708, "350 kt", "2x Rolls-Royce T56-A-427A", 2007, "Naval Cooperative Engagement Capability (CEC) quarterback with AN/APY-9 UHF radar detecting sea-skimmers over the horizon."),
    ("e-7a-wedgetail", "E-7A Wedgetail", "AEW&C", "Next-Gen Airborne Battle Management", "Boeing", "BA", "USAF / RAF / RAAF / ROKAF / NATO", "USA", 580.0, 18, 6480, "Mach 0.78", "2x CFM56-7B", 2004, "737-based MESA electronically scanned radar platform replacing legacy E-3 Sentry AWACS across USAF and NATO."),
    ("p-8a-poseidon", "P-8A Poseidon", "Maritime Patrol", "Anti-Submarine & Maritime ISR Aircraft", "Boeing", "BA", "U.S. Navy / UK / Australia / India / NATO", "USA", 175.0, 175, 7500, "Mach 0.82", "2x CFM56-7B", 2009, "737-800ERX maritime patrol jet deploying Mk 54 torpedoes, Harpoon/LRASM anti-ship missiles, and sonobuoys."),
    ("rc-135-rivet-joint", "RC-135V/W Rivet Joint", "ISR", "Strategic Signals Intelligence (SIGINT)", "L3Harris / Boeing", "LHX", "U.S. Air Force / RAF", "USA", 250.0, 20, 6500, "Mach 0.80", "4x CFM56 (F108)", 1961, "Premier airborne electronic intelligence and real-time geolocation platform upgraded continuously by L3Harris."),
    ("u-2s-dragon-lady", "U-2S Dragon Lady", "ISR", "High-Altitude Stratospheric Reconnaissance", "Lockheed Martin", "LMT", "U.S. Air Force", "USA", 120.0, 27, 10300, "Mach 0.72", "1x GE F118-GE-101", 1955, "Operates above 70,000 ft with modular SYERS-2C electro-optical and ASARS-2B radar imaging payloads."),
    ("ea-37b-compass-call", "EA-37B Compass Call", "Electronic Warfare", "Stand-Off Electromagnetic Attack", "L3Harris / Gulfstream", "LHX", "U.S. Air Force / Italy", "USA", 210.0, 10, 11000, "Mach 0.88", "2x Rolls-Royce BR725", 2023, "Gulfstream G550-based electromagnetic warfare jet disrupting enemy C2, radar, and air-defense networks."),
    ("e-6b-mercury", "E-6B Mercury (TACAMO)", "Command & Control", "Airborne Nuclear Command Post", "Boeing / Northrop Grumman", "BA", "U.S. Navy", "USA", 220.0, 16, 12200, "Mach 0.84", "4x CFM56-2A-2", 1987, "Relays nuclear command orders to submerged Ohio/Columbia-class SSBN submarines via trailing VLF wire antennas."),
    ("mc-130j-commando-ii", "MC-130J Commando II", "Special Operations", "Clandestine SOF Infiltration & Refueling", "Lockheed Martin", "LMT", "AFSOC", "USA", 115.0, 60, 4800, "362 kt", "4x Rolls-Royce AE 2100D3", 2011, "Terrain-following special operations airlifter supporting night helicopter refueling and Rapid Dragon palletized munitions."),

    # --- Unmanned Drones & Collaborative Combat Aircraft (10) ---
    ("mq-9-reaper", "MQ-9A/B Reaper & SkyGuardian", "Drone", "MALE Armed Reconnaissance UAV", "General Atomics", None, "USAF / UK / France / Italy / India", "USA", 32.0, 350, 1850, "260 kt", "1x Honeywell TPE331-10", 2001, "27+ hour endurance hunter-killer and maritime ISR drone carrying Hellfire, JDAM, and sonobuoy pods."),
    ("rq-4-global-hawk", "RQ-4B Global Hawk", "Drone", "HALE Strategic Reconnaissance UAV", "Northrop Grumman", "NOC", "USAF / NATO / Japan / South Korea", "USA", 131.0, 42, 22780, "310 kt", "1x Rolls-Royce F137", 1998, "60,000 ft, 32-hour endurance wide-area surveillance UAV serving USAF, NATO AGS, and Indo-Pacific allies."),
    ("mq-4c-triton", "MQ-4C Triton", "Drone", "HALE Maritime Wide-Area ISR UAV", "Northrop Grumman", "NOC", "U.S. Navy / RAAF", "USA", 145.0, 25, 15186, "310 kt", "1x Rolls-Royce AE 3007", 2013, "360-degree AESA maritime radar and SIGINT drone paired with P-8A Poseidon for persistent Pacific ocean tracking."),
    ("mq-25-stingray", "MQ-25A Stingray", "Drone", "Carrier-Based Unmanned Aerial Tanker", "Boeing", "BA", "U.S. Navy", "USA", 150.0, 8, 926, "Subsonic", "1x Rolls-Royce AE 3007N", 2019, "First operational carrier-based unmanned jet extending F/A-18 and F-35C strike radius by 300+ nautical miles."),
    ("xq-58a-valkyrie", "XQ-58A Valkyrie", "Drone", "Low-Cost Attritable Stealth UCAV", "Kratos Defense", "KTOS", "USAF / USMC", "USA", 6.0, 15, 5556, "Mach 0.85", "1x Turbofan", 2019, "Rail-launched, runway-independent tactical drone advancing autonomous loyal-wingman and EW missions for Kratos."),
    ("yfq-42a-cca", "YFQ-42A Collaborative Combat Aircraft", "Drone", "Autonomous Fighter Wingman (CCA)", "General Atomics", None, "U.S. Air Force", "USA", 25.0, 5, 2500, "High Subsonic", "1x Turbofan", 2025, "Increment 1 USAF Collaborative Combat Aircraft designed to fly air-to-air missile truck missions alongside F-35 and NGAD."),
    ("yfq-44a-fury", "YFQ-44A Fury (CCA)", "Drone", "Autonomous Fighter Wingman (CCA)", "Anduril Industries", None, "U.S. Air Force", "USA", 25.0, 5, 2500, "Mach 0.95", "1x Williams FJ44-4M", 2025, "High-G fighter-like autonomous drone powered by Anduril Lattice mission autonomy selected for USAF CCA Increment 1."),
    ("mq-1c-gray-eagle", "MQ-1C Gray Eagle 25M", "Drone", "Army Tactical Armed Reconnaissance UAV", "General Atomics", None, "U.S. Army", "USA", 21.0, 180, 1200, "167 kt", "1x Heavy-Fuel Engine", 2004, "Multi-domain Army division-level ISR and electronic warfare UAS with modernized open-architecture avionics."),
    ("switchblade-600", "Switchblade 600", "Loitering Munition", "Man-Portable Anti-Armor Loitering Drone", "AeroVironment", "AVAV", "U.S. Army / USMC / Allies", "USA", 0.22, 2000, 90, "100 kt", "Electric Pusher", 2020, "40-minute endurance loitering munition pairing Javelin-class anti-armor warhead with autonomous target tracking."),
    ("bayraktar-tb2", "Bayraktar TB2", "Drone", "Tactical Export MALE Combat UAV", "Baykar", None, "Turkey / Poland / NATO & 30+ Nations", "TUR", 5.0, 600, 300, "120 kt", "1x Rotax 912", 2014, "Widely exported tactical reconnaissance and precision-strike UAV proven across modern contested airspace."),

    # --- Helicopters & Tiltrotors (6) ---
    ("ah-64e-apache", "AH-64E Apache Guardian", "Rotorcraft", "Heavy Twin-Engine Attack Helicopter", "Boeing", "BA", "U.S. Army / UK / Poland / 15+ Nations", "USA", 52.0, 820, 476, "158 kt", "2x GE T700-GE-701D", 1975, "Premier armored-formation attack helicopter integrating Longbow radar, Spike NLOS, and manned-unmanned drone teaming."),
    ("uh-60m-black-hawk", "UH-60M / HH-60W Black Hawk", "Rotorcraft", "Medium-Lift Utility & CSAR Helicopter", "Sikorsky (Lockheed Martin)", "LMT", "U.S. Army / USAF / USN / 30+ Nations", "USA", 24.0, 2300, 590, "159 kt", "2x GE T700-GE-701D", 1974, "Global utility rotorcraft backbone slated to receive GE T901 Improved Turbine Engine upgrades."),
    ("ch-47f-chinook", "CH-47F Block II Chinook", "Rotorcraft", "Tandem-Rotor Heavy-Lift Helicopter", "Boeing", "BA", "U.S. Army / UK / Germany / Allies", "USA", 48.0, 550, 741, "170 kt", "2x Honeywell T55-GA-714A", 1961, "High-altitude heavy-lift tandem rotorcraft hauling artillery, troops, and 24,000 lb sling loads."),
    ("ch-53k-king-stallion", "CH-53K King Stallion", "Rotorcraft", "Super Heavy-Lift Expeditionary Helicopter", "Sikorsky (Lockheed Martin)", "LMT", "U.S. Marine Corps / Israel", "USA", 98.0, 35, 852, "170 kt", "3x GE T408-GE-400", 2015, "Most powerful helicopter in the U.S. military, lifting 36,000 lb externally from amphibious decks."),
    ("v-22-osprey", "MV-22B / CV-22B Osprey", "Rotorcraft", "Multi-Mission Tiltrotor Aircraft", "Bell / Boeing", "BA", "USMC / AFSOC / Japan", "USA", 84.0, 400, 1627, "275 kt", "2x Rolls-Royce T406", 1989, "Combines vertical helicopter takeoff with twice the speed and triple the range of conventional assault rotorcraft."),
    ("mv-75-valor", "Bell V-280 Valor (FLRAA)", "Rotorcraft", "Next-Gen Long-Range Assault Tiltrotor", "Bell (Textron)", None, "U.S. Army", "USA", 45.0, 4, 1480, "280 kt", "2x Rolls-Royce AE 1107F", 2017, "Winner of the U.S. Army Future Long-Range Assault Aircraft (FLRAA) program replacing Black Hawk fleets."),

    # --- Missiles, Air Defense & Hypersonics (10) ---
    ("patriot-pac-3-mse", "Patriot PAC-3 MSE", "Air Defense", "Hit-to-Kill Ballistic & Cruise Interceptor", "Lockheed Martin / RTX", "LMT", "U.S. Army / 18+ Allied Nations", "USA", 4.2, 4500, 120, "Mach 4+", "Dual-Pulse Solid Rocket Motor", 2008, "Kinetic hit-to-kill air and missile defense interceptor paired with RTX Patriot and LTAMDS 360-degree GaN radars."),
    ("thaad", "THAAD Interceptor System", "Air Defense", "Endo/Exoatmospheric Ballistic Missile Defense", "Lockheed Martin", "LMT", "U.S. Army / UAE / Saudi Arabia", "USA", 12.6, 800, 200, "Mach 8.2", "Single-Stage Solid + KKV", 1995, "High-altitude terminal ballistic missile defense system intercepting MRBM/IRBM warheads with AN/TPY-2 X-band radar."),
    ("sm-6-standard-missile", "RIM-174 Standard Missile-6 (SM-6)", "Missile", "Multi-Mission Naval Air, Surface & Hypersonic Defense", "RTX (Raytheon)", "RTX", "U.S. Navy / Australia / Japan", "USA", 4.3, 1200, 370, "Mach 3.5", "Mk 72 Booster + Mk 104 Dual-Thrust", 2008, "Versatile Aegis VLS interceptor capable of over-the-horizon air defense, sea-skimmer defense, and terminal hypersonic intercept."),
    ("sm-3-block-iia", "RIM-161 Standard Missile-3 (SM-3 Block IIA)", "Air Defense", "Exoatmospheric Midcourse Ballistic Interceptor", "RTX / Mitsubishi Heavy Industries", "RTX", "U.S. Navy / JMSDF / Aegis Ashore", "USA", 28.0, 250, 1200, "Mach 13+", "3-Stage Solid + Kinetic Warhead", 2015, "Co-developed U.S.-Japan Aegis interceptor destroying ballistic missiles in space outside Earth's atmosphere."),
    ("tomahawk-block-v", "BGM-109 Tomahawk Block V", "Missile", "Long-Range Subsonic Land-Attack & Maritime Cruise", "RTX (Raytheon)", "RTX", "U.S. Navy / UK / Australia / Japan", "USA", 2.0, 4000, 1600, "Mach 0.74", "1x Williams F415 Turbofan", 1983, "Ship- and submarine-launched precision cruise missile upgraded in Block Va for moving maritime ship targets."),
    ("agm-158b-jassm-er", "AGM-158B JASSM-ER / XR", "Missile", "Stealth Long-Range Standoff Cruise Missile", "Lockheed Martin", "LMT", "USAF / USN / Poland / Australia / Japan", "USA", 1.5, 4500, 1000, "High Subsonic", "1x Williams F107-WR-105", 2006, "Low-observable autonomous cruise missile providing standoff strike against hardened air-defense targets."),
    ("agm-158c-lrasm", "AGM-158C LRASM", "Missile", "Stealth Autonomous Anti-Ship Cruise Missile", "Lockheed Martin", "LMT", "U.S. Navy / USAF / RAAF", "USA", 3.2, 600, 560, "High Subsonic", "1x Williams F107-WR-105", 2013, "JASSM-derived anti-ship missile using passive RF/EO sensors to locate and sink warships in GPS-denied environments."),
    ("aim-120d-amraam", "AIM-120D-3 AMRAAM", "Missile", "Beyond-Visual-Range Air-to-Air Missile", "RTX (Raytheon)", "RTX", "USAF / USN / 40+ Allied Nations", "USA", 1.1, 15000, 160, "Mach 4.0", "Solid Rocket Motor", 1991, "Standard Western active-radar BVR air-to-air missile also deployed in NASAMS ground air-defense batteries."),
    ("prsm-increment-1", "Precision Strike Missile (PrSM)", "Missile", "Army Long-Range Tactical Ballistic Missile", "Lockheed Martin", "LMT", "U.S. Army / Australia", "USA", 1.6, 400, 500, "Mach 5+", "Solid Rocket Motor", 2019, "HIMARS/MLRS successor to ATACMS doubling pod capacity (2 per pod) and extending range past 500 km."),
    ("lrhw-dark-eagle", "LRHW Dark Eagle / Navy CPS", "Hypersonic", "Common Hypersonic Glide Body Boost-Glide Weapon", "Lockheed Martin / Northrop Grumman", "LMT", "U.S. Army / U.S. Navy", "USA", 41.0, 20, 2775, "Mach 17", "2-Stage Solid Booster + C-HGB", 2020, "Joint Army-Navy hypersonic boost-glide missile deploying on mobile transporter-erectors and Zumwalt/Virginia-class ships."),
]

# Top 50 Countries by Annual Military Spending (USD Billions, % GDP, NATO member, Region)
# Compiled from SIPRI Military Expenditure Database & NATO Defence Expenditure Reports (latest full-year / 2025-2026 baseline)
TOP_50_BUDGETS = [
    (1, "United States", "USA", "North America", True, 997.0, 3.4),
    (2, "China", "CHN", "Asia-Pacific", False, 314.0, 1.7),
    (3, "Russia", "RUS", "Europe / Eurasia", False, 149.0, 7.1),
    (4, "Germany", "DEU", "Europe", True, 96.5, 2.1),
    (5, "India", "IND", "Asia-Pacific", False, 86.1, 2.3),
    (6, "United Kingdom", "GBR", "Europe", True, 81.8, 2.3),
    (7, "Saudi Arabia", "SAU", "Middle East", False, 80.3, 7.3),
    (8, "Ukraine", "UKR", "Europe", False, 64.7, 34.0),
    (9, "France", "FRA", "Europe", True, 64.7, 2.1),
    (10, "Japan", "JPN", "Asia-Pacific", False, 55.3, 1.4),
    (11, "South Korea", "KOR", "Asia-Pacific", False, 47.6, 2.6),
    (12, "Israel", "ISR", "Middle East", False, 46.5, 8.8),
    (13, "Poland", "POL", "Europe", True, 44.2, 4.7),
    (14, "Italy", "ITA", "Europe", True, 38.0, 1.6),
    (15, "Australia", "AUS", "Asia-Pacific", False, 34.8, 2.0),
    (16, "Canada", "CAN", "North America", True, 30.5, 1.4),
    (17, "Turkey", "TUR", "Europe / Middle East", True, 25.0, 2.1),
    (18, "Spain", "ESP", "Europe", True, 24.6, 1.4),
    (19, "Netherlands", "NLD", "Europe", True, 23.2, 2.0),
    (20, "Algeria", "DZA", "Africa", False, 21.8, 8.0),
    (21, "Brazil", "BRA", "Latin America", False, 20.9, 1.0),
    (22, "United Arab Emirates", "ARE", "Middle East", False, 20.5, 3.9),
    (23, "Taiwan", "TWN", "Asia-Pacific", False, 19.7, 2.5),
    (24, "Mexico", "MEX", "North America", False, 16.7, 0.9),
    (25, "Singapore", "SGP", "Asia-Pacific", False, 15.1, 2.8),
    (26, "Sweden", "SWE", "Europe", True, 13.8, 2.2),
    (27, "Pakistan", "PAK", "Asia-Pacific", False, 10.2, 2.7),
    (28, "Norway", "NOR", "Europe", True, 10.4, 2.2),
    (29, "Indonesia", "IDN", "Asia-Pacific", False, 11.0, 0.8),
    (30, "Denmark", "DNK", "Europe", True, 10.0, 2.4),
    (31, "Romania", "ROU", "Europe", True, 9.6, 2.5),
    (32, "Colombia", "COL", "Latin America", False, 10.5, 2.9),
    (33, "Belgium", "BEL", "Europe", True, 8.6, 1.3),
    (34, "Greece", "GRC", "Europe", True, 8.0, 3.1),
    (35, "Iran", "IRN", "Middle East", False, 7.9, 2.0),
    (36, "Kuwait", "KWT", "Middle East", False, 7.8, 4.8),
    (37, "Finland", "FIN", "Europe", True, 7.3, 2.4),
    (38, "Czechia", "CZE", "Europe", True, 6.8, 2.1),
    (39, "Switzerland", "CHE", "Europe", False, 6.7, 0.7),
    (40, "Vietnam", "VNM", "Asia-Pacific", False, 6.5, 1.5),
    (41, "Thailand", "THA", "Asia-Pacific", False, 5.8, 1.1),
    (42, "Philippines", "PHL", "Asia-Pacific", False, 6.1, 1.3),
    (43, "Oman", "OMN", "Middle East", False, 5.9, 5.4),
    (44, "Chile", "CHL", "Latin America", False, 5.5, 1.6),
    (45, "Iraq", "IRQ", "Middle East", False, 6.2, 2.4),
    (46, "Morocco", "MAR", "Africa", False, 5.5, 3.6),
    (47, "Portugal", "PRT", "Europe", True, 4.9, 1.6),
    (48, "Austria", "AUT", "Europe", False, 4.8, 0.9),
    (49, "Hungary", "HUN", "Europe", True, 4.7, 2.1),
    (50, "Malaysia", "MYS", "Asia-Pacific", False, 4.5, 1.0),
]

US_DOD_BY_YEAR = [
    {"fy": "FY2020", "totalB": 714.0, "armyB": 176.9, "navyUsmcB": 205.6, "airSpaceB": 205.0, "defenseWideB": 126.5, "status": "Enacted"},
    {"fy": "FY2021", "totalB": 705.4, "armyB": 173.4, "navyUsmcB": 207.1, "airSpaceB": 204.2, "defenseWideB": 120.7, "status": "Enacted"},
    {"fy": "FY2022", "totalB": 742.3, "armyB": 175.4, "navyUsmcB": 211.7, "airSpaceB": 212.8, "defenseWideB": 142.4, "status": "Enacted"},
    {"fy": "FY2023", "totalB": 816.7, "armyB": 185.9, "navyUsmcB": 244.7, "airSpaceB": 243.5, "defenseWideB": 142.6, "status": "Enacted"},
    {"fy": "FY2024", "totalB": 841.4, "armyB": 185.5, "navyUsmcB": 255.8, "airSpaceB": 259.2, "defenseWideB": 140.9, "status": "Enacted"},
    {"fy": "FY2025", "totalB": 849.8, "armyB": 185.9, "navyUsmcB": 257.6, "airSpaceB": 262.0, "defenseWideB": 144.3, "status": "Enacted"},
    {"fy": "FY2026", "totalB": 895.2, "armyB": 193.5, "navyUsmcB": 272.4, "airSpaceB": 278.5, "defenseWideB": 150.8, "status": "Enacted / NDAA"},
    {"fy": "FY2027", "totalB": 924.7, "armyB": 198.2, "navyUsmcB": 284.1, "airSpaceB": 289.4, "defenseWideB": 153.0, "status": "PB / NDAA Est."},
]

GLOBAL_CARRIERS = [
    {"country": "United States", "fleetCarriers": 11, "amphibiousCarriers": 9, "flagships": "Gerald R. Ford-class (CVN-78), Nimitz-class (10x CVN)"},
    {"country": "China", "fleetCarriers": 3, "amphibiousCarriers": 4, "flagships": "Fujian (Type 003 EMALS), Shandong, Liaoning, Type 075/076 LHD"},
    {"country": "United Kingdom", "fleetCarriers": 2, "amphibiousCarriers": 0, "flagships": "HMS Queen Elizabeth, HMS Prince of Wales (F-35B)"},
    {"country": "India", "fleetCarriers": 2, "amphibiousCarriers": 0, "flagships": "INS Vikrant, INS Vikramaditya"},
    {"country": "Italy", "fleetCarriers": 2, "amphibiousCarriers": 1, "flagships": "ITS Cavour (F-35B), ITS Trieste LHD"},
    {"country": "Japan", "fleetCarriers": 0, "amphibiousCarriers": 2, "flagships": "JS Izumo, JS Kaga (modified for F-35B STOVL operations)"},
    {"country": "France", "fleetCarriers": 1, "amphibiousCarriers": 3, "flagships": "FS Charles de Gaulle (nuclear CATOBAR, Rafale M), Mistral-class"},
    {"country": "Russia", "fleetCarriers": 1, "amphibiousCarriers": 0, "flagships": "Admiral Kuznetsov (long-term refit / non-operational)"},
    {"country": "Spain", "fleetCarriers": 0, "amphibiousCarriers": 1, "flagships": "Juan Carlos I LHD (AV-8B Harrier II)"},
    {"country": "Turkey", "fleetCarriers": 0, "amphibiousCarriers": 1, "flagships": "TCG Anadolu (drone / helicopter carrier)"},
]

US_NAVY_FLEET = [
    {"shipClass": "Nuclear Aircraft Carriers (CVN)", "count": 11, "builder": "Huntington Ingalls (HII)", "notes": "10 Nimitz-class + USS Gerald R. Ford; JFK (CVN-79) delivering"},
    {"shipClass": "Ballistic Missile Submarines (SSBN)", "count": 14, "builder": "General Dynamics (GD) / HII", "notes": "Ohio-class transitioning to 12 Columbia-class SSBNs"},
    {"shipClass": "Fast Attack & Guided Missile Subs (SSN / SSGN)", "count": 53, "builder": "GD Electric Boat / HII", "notes": "Virginia-class, Los Angeles-class, Seawolf-class, 4 Ohio SSGNs"},
    {"shipClass": "Guided Missile Destroyers (DDG)", "count": 74, "builder": "GD Bath Iron Works / HII Ingalls", "notes": "Arleigh Burke-class Flight I/IIA/III Aegis + 3 Zumwalt-class"},
    {"shipClass": "Guided Missile Cruisers (CG)", "count": 9, "builder": "HII Ingalls / Bath Iron Works", "notes": "Ticonderoga-class Aegis cruisers undergoing phased retirement"},
    {"shipClass": "Amphibious Assault Ships (LHA / LHD)", "count": 9, "builder": "HII Ingalls Shipbuilding", "notes": "America-class and Wasp-class operating F-35B and MV-22B"},
    {"shipClass": "Amphibious Transport Docks & Dock Landing (LPD / LSD)", "count": 23, "builder": "HII Ingalls Shipbuilding", "notes": "San Antonio-class Flight I/II and Whidbey Island/Harpers Ferry"},
    {"shipClass": "Littoral Combat Ships & Frigates (LCS / FFG)", "count": 26, "builder": "Lockheed Martin / Austal / Fincantieri", "notes": "Freedom/Independence LCS + Constellation-class FFG-62 program"},
    {"shipClass": "Combat Logistics & Support Vessels", "count": 76, "builder": "GD NASSCO / Bollinger / Others", "notes": "John Lewis-class oilers, dry cargo, tenders, and mine countermeasures"},
]


def write_json(path, payload):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


def main():
    now_iso = datetime.now(timezone.utc).isoformat()

    systems = []
    for row in RAW_SYSTEMS:
        (slug, name, cat, role, prime, ticker, branch, country, cost_m, fleet, range_km, speed, prop, first_flight, notes) = row
        systems.append({
            "slug": slug,
            "name": name,
            "category": cat,
            "role": role,
            "primeContractor": prime,
            "primeTicker": ticker,
            "serviceBranch": branch,
            "country": country,
            "unitCostM": cost_m,
            "activeFleetCount": fleet,
            "rangeKm": range_km,
            "maxSpeed": speed,
            "propulsion": prop,
            "firstFlightYear": first_flight,
            "notes": notes,
        })

    aircraft_payload = {
        "fetchedAt": now_iso,
        "source": "U.S. DoD SAR / Comptroller Budget Disclosures, Allied Defense Ministries & AerospaceQuant",
        "systemCount": len(systems),
        "categories": sorted({s["category"] for s in systems}),
        "totalTrackedUnits": sum(s["activeFleetCount"] for s in systems),
        "systems": systems,
    }
    write_json(DATA_DIR / "military_aircraft.json", aircraft_payload)
    write_json(API_DIR / "military-aircraft.json", aircraft_payload)

    # Sort Top 50 budgets descending by spending and re-rank cleanly
    sorted_budgets = sorted(TOP_50_BUDGETS, key=lambda x: x[5], reverse=True)
    countries = []
    for idx, (_, name, code, region, nato, spend_b, gdp_pct) in enumerate(sorted_budgets, start=1):
        countries.append({
            "rank": idx,
            "country": name,
            "code": code,
            "region": region,
            "natoMember": nato,
            "meetsNato2Pct": nato and gdp_pct >= 2.0,
            "spendingB": spend_b,
            "gdpPct": gdp_pct,
        })

    total_top50_b = round(sum(c["spendingB"] for c in countries), 1)
    nato_in_top50 = [c for c in countries if c["natoMember"]]
    nato_meeting_2pct = [c for c in nato_in_top50 if c["meetsNato2Pct"]]

    budgets_payload = {
        "fetchedAt": now_iso,
        "source": "SIPRI Military Expenditure Database, NATO Defence Expenditure Reports, U.S. DoD Comptroller & U.S. Naval Vessel Register",
        "countryCount": len(countries),
        "top50TotalSpendingB": total_top50_b,
        "natoMembersTracked": len(nato_in_top50),
        "natoMeeting2PctCount": len(nato_meeting_2pct),
        "countries": countries,
        "usDodBudgetByYear": US_DOD_BY_YEAR,
        "globalCarriers": GLOBAL_CARRIERS,
        "usNavyBattleForce": US_NAVY_FLEET,
        "usNavyTotalBattleForce": sum(s["count"] for s in US_NAVY_FLEET),
    }
    write_json(DATA_DIR / "defense_budgets.json", budgets_payload)
    write_json(API_DIR / "defense-budgets.json", budgets_payload)

    print("=== MILESTONE 3 DATA SUMMARY ===")
    print(f"  Military aircraft & missile systems: {len(systems)} (total units: {aircraft_payload['totalTrackedUnits']:,})")
    print(f"  Global defense budgets tracked:      {len(countries)} nations (${total_top50_b:,.1f}B combined)")
    print(f"  NATO members in Top 50:              {len(nato_in_top50)} ({len(nato_meeting_2pct)} at >= 2.0% GDP)")
    print(f"  U.S. DoD budget years:               {len(US_DOD_BY_YEAR)} (FY2020-FY2027)")
    print(f"  U.S. Navy battle force total:        {budgets_payload['usNavyTotalBattleForce']} ships")


if __name__ == "__main__":
    main()
