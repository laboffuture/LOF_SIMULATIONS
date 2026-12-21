// Central project registry for the LOF Simulations gallery.
// To add a new live project: drop its index.html in sims/<category>/<SimName>/,
// then add one entry here with status "live" and the matching url.
// Placeholder entries (status "coming-soon") have no url and render as inert cards.

const PROJECTS = [
  // ---------------- ROBOTICS ----------------
  { id: "alien-waypoint-decoder", title: "Alien Waypoint Decoder", category: "robotics", status: "live", url: "../sims/robotics/AlienWaypointDecoder/index.html", description: "Decode alien signal waypoints and guide a rover through them." },
  { id: "heat-seeker-rover", title: "Heat Seeker Rover", category: "robotics", status: "live", url: "../sims/robotics/HeatSeekerRover/index.html", description: "A rover that tracks and homes in on heat signatures." },
  { id: "shadow-triggered-escape-bot", title: "Shadow-Triggered Escape Bot", category: "robotics", status: "live", url: "../sims/robotics/ShadowTriggeredEscapeBot/index.html", description: "A bot that reacts to shadow triggers to plan an escape route." },
  { id: "axes-3", title: "Axes-3", category: "robotics", status: "live", url: "../sims/robotics/Axes3/index.html", description: "Drive a 3DOF robotic arm with real Python-to-Arduino serial commands to pick and place objects." },
  { id: "invisible-line-patrol-bot", title: "Invisible Line Patrol Bot", category: "robotics", status: "live", url: "../sims/robotics/InvisibleLinePatrolBot/index.html", description: "Track an invisible UV path with dual sensors, gear-driven walking legs, and spiral patrol search." },
  { id: "cosmic-pulse-tracker", title: "Cosmic Pulse Tracker", category: "robotics", status: "live", url: "../sims/robotics/CosmicPulseTracker/index.html", description: "Hunt a lost beacon in a dark alien zone: decode broken RF pulse patterns from signal strength, bars, and buzzer speed." },
  { id: "aquanova", title: "AquaNova", category: "robotics", status: "live", url: "../sims/robotics/AquaNova/index.html", description: "Build and test the AquaNova rover, then patrol a habitat of rats and leaking pipes: read its motion and water alerts on the OLED and web dashboard, and respond before damage spreads." },
  { id: "dj-bot", title: "Heartbeat DJ Bot", category: "robotics", status: "live", url: "../sims/robotics/HeartbeatDJBot/index.html", description: "Read a crew member's pulse and the cabin noise, then watch two thresholds pick the music the DFPlayer sends to the speaker." },
  { id: "lost-bot-thermal-shield", title: "Automating Lost Bot's Cooling System", category: "robotics", status: "live", url: "../sims/robotics/AutomatingLostBotCoolingSystem/index.html", description: "See inside the Lost Bot as its cooling system works: fan speed, airflow and venting follow the temperature and smoke sensors, and overheating or heavy smoke throttles the rover or shuts every system down." },
  { id: "starlight-decoder-lab", title: "Star Spectrum Decoder", category: "robotics", status: "live", url: "../sims/robotics/StarSpectrumDecoder/index.html", description: "Swish a colour wand at an AS7341 spectral sensor and watch it decode the light into a star identity, channel by spectral channel." },
  { id: "bluetooth-navigator", title: "Bluetooth Navigator", category: "robotics", status: "live", url: "../sims/robotics/BluetoothNavigator/simulation.html", description: "Pair a master controller with a rover receiver wirelessly and steer through commands." },
  { id: "lost-bot-navigator-rover", title: "Lost Bot Navigation", category: "robotics", status: "live", url: "../sims/robotics/LostBotNavigatorRover/simulation.html", description: "Navigate obstacles using distance sensor feedback with adaptive speed and emergency stops." },
  { id: "stability-scout-rover", title: "Stability Scout", category: "robotics", status: "live", url: "../sims/robotics/StabilityScoutRover/simulation.html", description: "Analyze terrain stability with compass heading disturbances and manage rover balance and speed." },
  { id: "magnetic-heading-patrol", title: "Magnetic Heading Patrol", category: "robotics", status: "live", url: "../sims/robotics/MagnetSecurityRover/index.html", description: "Guard two zones of a space base: a magnetometer keeps the rover on its heading while an AMG8833 thermal sensor spots intruders and sounds the alarm." },
  { id: "axes-6", title: "Axes 6", category: "robotics", status: "live", url: "../sims/robotics/Axes6/simulation.html", description: "Command a six-axis robotic arm: send BASE, SHOULDER, ELBOW, WRIST and GRIPPER commands or set exact servo angles, then pick, rotate and place an object on its target outline." },
  { id: "cosmicgrip-rover", title: "CosmicGrip Control Station", category: "robotics", status: "live", url: "../sims/robotics/CosmicGripRover/simulation.html", description: "Drive a rover with a six-axis arm from a web dashboard: buttons steer the motors, sliders set servo angles, and every command travels over Wi-Fi to the ESP32 on a salvage mission." },
  ...Array.from({ length: 14 }, (_, i) => ({
    id: `robotics-coming-soon-${i + 17}`,
    title: `Robotics Project ${String(i + 16).padStart(2, "0")}`,
    category: "robotics",
    status: "coming-soon",
    description: "Coming soon.",
  })),

  // ---------------- AEROSPACE ----------------
  { id: "airfoil-tester", title: "Airfoil Lift Tester", category: "aerospace", status: "live", url: "../sims/aerospace/AirfoilTester/AirfoilTester.html", description: "Test airfoil shapes and see how they generate lift." },
  { id: "catapult-glider", title: "Catapult Glider", category: "aerospace", status: "live", url: "../sims/aerospace/CatapultGlider/CatapultGlider.html", description: "Launch a glider from a catapult and study its flight path." },
  { id: "uttm", title: "UTTM — Universal Thrust Testing Machine", category: "aerospace", status: "live", url: "../sims/aerospace/UTTM/UTTM.html", description: "Bench-test motor and propeller combinations to find the best safe thrust setup." },
  { id: "darrieus-turbine", title: "Darrieus Turbine", category: "aerospace", status: "live", url: "../sims/aerospace/DarrieusTurbine/DarrieusTurbine.html", description: "Spin up a helical vertical-axis wind turbine and charge a device with the power it generates." },
  { id: "solar-charging-station", title: "Solar Charging Station", category: "aerospace", status: "live", url: "../sims/aerospace/SolarChargingStation/SolarChargingStation.html", description: "Turn solar panels toward the sun through five seasons at a coastal house or a city office tower, and run the loads from the grid by day and the stored solar battery after dark." },
  { id: "space-capsule", title: "Space Capsule", category: "aerospace", status: "live", url: "../sims/aerospace/SpaceCapsule/SpaceCapsule.html", description: "Configure a returning crew capsule — mass, payload, parachute, deploy height, wind — and fly the re-entry to a safe water splashdown." },
  { id: "navigation-radar-system", title: "Navigation Radar System", category: "aerospace", status: "live", url: "../sims/aerospace/NavigationRadarSystem/NavigationRadarSystem.html", description: "Sweep radar angles to detect distance, direction, and obstacles through fog and blind zones." },
  { id: "anemometer", title: "Anemometer", category: "aerospace", status: "live", url: "../sims/aerospace/Anemometer/Anemometer.html", description: "Change the wind's speed, direction and gusts, watch the cups spin, and see how rotor RPM becomes a measured wind speed." },
  { id: "hydraulic-landing-gear", title: "Hydraulic Landing Gear", category: "aerospace", status: "live", url: "../sims/aerospace/HydraulicLandingGear/HydraulicLandingGear.html", description: "Fly a full take-off and landing in three aircraft: retract and extend the hydraulic gear inside each time window, and see the firm, hard, collapse or belly-landing consequence when you are late." },
  { id: "anti-icing-system", title: "Anti-Icing System", category: "aerospace", status: "live", url: "../sims/aerospace/AntiIcingSystem/simulation.html", description: "Inspect an aircraft on the apron, pick De-Icing, Anti-Icing or No Action for the weather, then watch the take-off and flight show the consequence of your decision." },
  { id: "emergency-messenger-system", title: "Emergency Messenger System", category: "aerospace", status: "live", url: "../sims/aerospace/EmergencyMessengerSystem/simulation.html", description: "When a storm knocks out the mobile network, power up the EMS, send SOS, Medical Help or Food & Water by radio, and watch the rescue team respond." },
  { id: "rc-plane", title: "RC Plane", category: "aerospace", status: "live", url: "../sims/aerospace/RCPlane/simulation.html", description: "Fly an RC trainer plane with a real Mode 2 transmitter: throttle, elevator, rudder and ailerons. Take off, bank turns, handle wind and stalls, and land on the runway." },
  { id: "autonomous-drone", title: "Autonomous Drone", category: "aerospace", status: "live", url: "../sims/aerospace/AutonomousDrone/simulation.html", description: "Plan a rescue drone mission: waypoints, altitude, speed, payload and drop timing. Fly it autonomously and land the payload inside the target zone, even in wind." },
  ...Array.from({ length: 17 }, (_, i) => ({
    id: `aerospace-coming-soon-${i + 14}`,
    title: `Aerospace Project ${String(i + 14).padStart(2, "0")}`,
    category: "aerospace",
    status: "coming-soon",
    description: "Coming soon.",
  })),

  // ---------------- SPACE & ASTRONOMY ----------------
  { id: "solsync", title: "SolSync", category: "space-astronomy", status: "live", url: "../sims/space-astronomy/SolSync/simulation.html", description: "Explore Moon phases, tidal locking, and eclipses through orbit and telescope views." },
  { id: "orbital-spin", title: "Orbital Spin", category: "space-astronomy", status: "live", url: "../sims/space-astronomy/OrbitalSpin/simulation.html", description: "Launch satellites and shape their orbits in an interactive orbital mechanics sandbox." },
  { id: "dragonfly-rotorcraft", title: "Dragonfly Rotorcraft", category: "space-astronomy", status: "live", url: "../sims/space-astronomy/DragonflyRotorcraft/simulation.html", description: "Free-exploration flight physics lab: experiment with gravity, thrust, and trajectories." },
  { id: "mirror-maze-spectrum", title: "Mirror Maze Spectrum", category: "space-astronomy", status: "live", url: "../sims/space-astronomy/MirrorMazeSpectrum/simulation.html", description: "An optics bench: bend, split, and color a light beam with mirrors, prisms, gratings, filters, and lenses." },
  { id: "aerovoyage", title: "AeroVoyage", category: "space-astronomy", status: "live", url: "../sims/space-astronomy/AeroVoyage/simulation.html", description: "Fly one rotor drone across Earth, Mars, Titan, and the Moon to see why the same design behaves differently on each world." },
  { id: "lift-off", title: "Lift-Off", category: "space-astronomy", status: "live", url: "../sims/space-astronomy/LiftOff/simulation.html", description: "Build a pressure rocket — nose, body, fins, and launch pressure — then launch it and read altitude, drag, and stability from the flight." },
  { id: "aero-build", title: "Aero Build", category: "space-astronomy", status: "live", url: "../sims/space-astronomy/AeroBuild/simulation.html", description: "Design a motor-powered rocket from a real motor designation, check its stability, then launch it into wind, staging, and recovery." },
  { id: "astro-build", title: "Astro Build", category: "space-astronomy", status: "live", url: "../sims/space-astronomy/AstroBuild/simulation.html", description: "Snap the real ISS together from modules, truss and solar wings — each tagged with the country that built it — then fly it around Earth: arrays tracking the Sun, power dipping through the shadow, and a look inside every module." },
  { id: "orbit-hunter", title: "Orbit Hunter", category: "space-astronomy", status: "live", url: "../sims/space-astronomy/OrbitHunter/simulation.html", description: "Explore orbital mechanics by adjusting satellite altitude, speed, period, and eccentricity." },
  { id: "stargazers-portal", title: "Stargazer's Portal", category: "space-astronomy", status: "live", url: "../sims/space-astronomy/StargazersPortal/simulation.html", description: "Pan a real night sky map, identify authentic constellation patterns, and collect them in your Star-Map Scrapbook." },
  { id: "measuring-the-cosmos", title: "Measuring the Cosmos", category: "space-astronomy", status: "live", url: "../sims/space-astronomy/MeasuringTheCosmos/simulation.html", description: "Jump from the Sun to Neptune in equal, real, and log scale to feel how unevenly the planets are spaced." },
  { id: "lithogram", title: "Lithogram: Belt Survey", category: "space-astronomy", status: "live", url: "../sims/space-astronomy/Lithogram/simulation.html", description: "Fly a survey ship inward through the asteroid belt: read brightness, spectra, density and radar, classify each asteroid with Bayes' rule, mine it against tiny gravity, and file a Field Report." },
  { id: "cosmic-eye", title: "Cosmic Eye", category: "space-astronomy", status: "live", url: "../sims/space-astronomy/CosmicEye/simulation.html", description: "A spectrometer with real starlight inside: match the lines of the Sun, stars and a galaxy to elements, switch prism and grating, and see the Crab Nebula from radio to gamma rays." },
  { id: "terrain-trek", title: "Terrain Trek: Rover Operations", category: "space-astronomy", status: "live", url: "../sims/space-astronomy/TerrainTrek/simulation.html", description: "Drive a faulty Mars rover, find what is wrong from telemetry alone, make one swap at the pit stop, and see what every swap would have done on the same ground." },
  { id: "atmos-lab", title: "AtmosLab: Two Planets", category: "space-astronomy", status: "live", url: "../sims/space-astronomy/AtmosLab/simulation.html", description: "Compare the air of Earth and Mars: see how distance, albedo, pressure, water vapour and ozone set each planet's temperature, its day-night swing and the UV reaching the ground." },
  { id: "water-hunt-on-mars", title: "Water Hunt on Mars: Subsurface Survey", category: "space-astronomy", status: "live", url: "../sims/space-astronomy/WaterHuntOnMars/simulation.html", description: "Be the mission scientist: send Perseverance to drill a few chosen squares, use orbiter neutron and radar passes, and find the buried ice before the probes or the daylight run out." },
  ...Array.from({ length: 14 }, (_, i) => ({
    id: `space-astronomy-coming-soon-${i + 17}`,
    title: `Space & Astronomy Project ${String(i + 17).padStart(2, "0")}`,
    category: "space-astronomy",
    status: "coming-soon",
    description: "Coming soon.",
  })),
];

const CATEGORIES = [
  {
    id: "robotics",
    title: "Robotics",
    description: "Rovers, bots, and autonomous machines.",
    accent: "#2563eb",
    icon: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="8" width="16" height="12" rx="2"/><circle cx="9" cy="14" r="1.4" fill="currentColor" stroke="none"/><circle cx="15" cy="14" r="1.4" fill="currentColor" stroke="none"/><path d="M12 8V4"/><circle cx="12" cy="3" r="1.2" fill="currentColor" stroke="none"/><path d="M2 12v3M22 12v3"/></svg>`,
  },
  {
    id: "aerospace",
    title: "Aerospace",
    description: "Flight, propulsion, and aircraft systems.",
    accent: "#dc2626",
    icon: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2.5c1.8 1.8 2.5 4 2.5 7v4l6 3.5v2l-6-1.8V21l2 1.5v1.2l-3.5-1-3.5 1v-1.2l2-1.5v-3.8L5.5 19v-2l6-3.5V9.5c0-3 .7-5.2 2.5-7Z"/></svg>`,
  },
  {
    id: "space-astronomy",
    title: "Space & Astronomy",
    description: "Planets, orbits, and the cosmos.",
    accent: "#7c3aed",
    icon: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4.5"/><ellipse cx="12" cy="12" rx="10" ry="3.2" transform="rotate(-20 12 12)"/></svg>`,
  },
];
