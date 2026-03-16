 (function () {
  const config = window.COASTAL_SIEGE_CONFIG;
  const battlefield = document.getElementById("battlefield");
  const battlefieldContext = battlefield.getContext("2d");
  const populationChart = document.getElementById("populationChart");
  const threatChart = document.getElementById("threatChart");
  const populationContext = populationChart.getContext("2d");
  const threatContext = threatChart.getContext("2d");

  const headlineStats = document.getElementById("headlineStats");
  const missionMetrics = document.getElementById("missionMetrics");
  const statusRibbon = document.getElementById("statusRibbon");
  const hotspotTray = document.getElementById("hotspotTray");
  const snapshotCards = document.getElementById("snapshotCards");
  const featuredCity = document.getElementById("featuredCity");
  const pressurePanel = document.getElementById("pressurePanel");
  const upgradeLab = document.getElementById("upgradeLab");
  const operationsPanel = document.getElementById("operationsPanel");
  const cityStatus = document.getElementById("cityStatus");
  const eventLog = document.getElementById("eventLog");
  const pauseButton = document.getElementById("pauseButton");
  const fullscreenButton = document.getElementById("fullscreenButton");
  const resetButton = document.getElementById("resetButton");
  const downloadButton = document.getElementById("downloadButton");
  const mobilePauseButton = document.getElementById("mobilePauseButton");
  const mobileFullscreenButton = document.getElementById("mobileFullscreenButton");
  const mobileResetButton = document.getElementById("mobileResetButton");
  const mobileExportButton = document.getElementById("mobileExportButton");
  const stepInput = document.getElementById("stepInput");
  const speedInput = document.getElementById("speedInput");
  const stepValue = document.getElementById("stepValue");
  const speedValue = document.getElementById("speedValue");
  const panelTabs = document.getElementById("panelTabs");
  const panelScreens = Array.from(document.querySelectorAll(".panel-screen"));
  const WORLD_GEOJSON_URL = "https://cdn.jsdelivr.net/gh/holtzy/D3-graph-gallery@master/DATA/world.geojson";

  const cityLayout = {
    Tokyo: { lat: 35.6762, lon: 139.6503 },
    Shanghai: { lat: 31.2304, lon: 121.4737 },
    Singapore: { lat: 1.3521, lon: 103.8198 },
    Mumbai: { lat: 19.076, lon: 72.8777 },
    "New York": { lat: 40.7128, lon: -74.006 },
    "Los Angeles": { lat: 34.0522, lon: -118.2437 },
    Rio: { lat: -22.9068, lon: -43.1729 },
    Sydney: { lat: -33.8688, lon: 151.2093 },
    London: { lat: 51.5074, lon: -0.1278 },
    Hamburg: { lat: 53.5511, lon: 9.9937 },
    "Cape Town": { lat: -33.9249, lon: 18.4241 },
    Istanbul: { lat: 41.0082, lon: 28.9784 },
    Dubai: { lat: 25.2048, lon: 55.2708 },
    "Hong Kong": { lat: 22.3193, lon: 114.1694 },
    Miami: { lat: 25.7617, lon: -80.1918 }
  };

  const seaApproachVectors = {
    Tokyo: { dLon: 18, dLat: 2 },
    Shanghai: { dLon: 18, dLat: 0 },
    Singapore: { dLon: 10, dLat: -8 },
    Mumbai: { dLon: -16, dLat: 0 },
    "New York": { dLon: 18, dLat: -2 },
    "Los Angeles": { dLon: -20, dLat: 0 },
    Rio: { dLon: 18, dLat: 0 },
    Sydney: { dLon: 18, dLat: 0 },
    London: { dLon: -10, dLat: -6 },
    Hamburg: { dLon: 8, dLat: 6 },
    "Cape Town": { dLon: 2, dLat: -16 },
    Istanbul: { dLon: 10, dLat: -6 },
    Dubai: { dLon: 10, dLat: -8 },
    "Hong Kong": { dLon: 12, dLat: -6 },
    Miami: { dLon: 16, dLat: -4 }
  };

  const landMasses = [
    [
      { lon: -168, lat: 72 }, { lon: -148, lat: 70 }, { lon: -132, lat: 58 }, { lon: -126, lat: 49 },
      { lon: -123, lat: 38 }, { lon: -117, lat: 31 }, { lon: -112, lat: 25 }, { lon: -101, lat: 19 },
      { lon: -90, lat: 18 }, { lon: -82, lat: 24 }, { lon: -78, lat: 33 }, { lon: -74, lat: 41 },
      { lon: -66, lat: 46 }, { lon: -54, lat: 55 }, { lon: -60, lat: 65 }, { lon: -86, lat: 76 },
      { lon: -120, lat: 77 }, { lon: -150, lat: 74 }
    ],
    [
      { lon: -82, lat: 12 }, { lon: -74, lat: 8 }, { lon: -68, lat: -2 }, { lon: -60, lat: -10 },
      { lon: -55, lat: -20 }, { lon: -52, lat: -34 }, { lon: -58, lat: -52 }, { lon: -70, lat: -55 },
      { lon: -78, lat: -32 }, { lon: -81, lat: -6 }
    ],
    [
      { lon: -54, lat: 60 }, { lon: -42, lat: 64 }, { lon: -30, lat: 74 }, { lon: -40, lat: 82 },
      { lon: -56, lat: 80 }, { lon: -64, lat: 70 }
    ],
    [
      { lon: -11, lat: 36 }, { lon: -5, lat: 44 }, { lon: 4, lat: 51 }, { lon: 18, lat: 59 },
      { lon: 36, lat: 65 }, { lon: 62, lat: 71 }, { lon: 94, lat: 72 }, { lon: 122, lat: 64 },
      { lon: 146, lat: 56 }, { lon: 165, lat: 58 }, { lon: 178, lat: 50 }, { lon: 170, lat: 36 },
      { lon: 147, lat: 22 }, { lon: 123, lat: 20 }, { lon: 106, lat: 8 }, { lon: 96, lat: 21 },
      { lon: 80, lat: 24 }, { lon: 70, lat: 8 }, { lon: 58, lat: 23 }, { lon: 43, lat: 12 },
      { lon: 34, lat: 30 }, { lon: 24, lat: 38 }, { lon: 14, lat: 43 }, { lon: 2, lat: 43 }
    ],
    [
      { lon: -18, lat: 35 }, { lon: -5, lat: 37 }, { lon: 12, lat: 35 }, { lon: 23, lat: 32 },
      { lon: 32, lat: 24 }, { lon: 34, lat: 10 }, { lon: 42, lat: -12 }, { lon: 34, lat: -29 },
      { lon: 19, lat: -35 }, { lon: 9, lat: -30 }, { lon: -1, lat: -6 }, { lon: -12, lat: 14 }
    ],
    [
      { lon: 112, lat: -11 }, { lon: 154, lat: -11 }, { lon: 154, lat: -44 }, { lon: 113, lat: -43 }
    ]
  ];

  const worldMap = {
    features: null,
    status: "idle"
  };

  const upgradeCatalog = [
    {
      key: "fleetSize",
      name: "Wolfpack Doctrine",
      description: "Spawns larger pirate formations.",
      baseCost: 12,
      maxLevel: 5
    },
    {
      key: "fastEngines",
      name: "Fast Engines",
      description: "Fleets travel faster and hit before defenses organize.",
      baseCost: 11,
      maxLevel: 5
    },
    {
      key: "heavyCannons",
      name: "Heavy Cannons",
      description: "Improves pirate combat strength against modern defenses.",
      baseCost: 12,
      maxLevel: 5
    },
    {
      key: "blackMarket",
      name: "Black Market Network",
      description: "Generates more gold from controlled ports and random loot.",
      baseCost: 10,
      maxLevel: 5
    },
    {
      key: "saboteurs",
      name: "Harbor Saboteurs",
      description: "Weakens civilian weapon readiness in targeted ports.",
      baseCost: 13,
      maxLevel: 5
    }
  ];

  const operationsCatalog = [
    {
      key: "raid",
      name: "Launch Raid",
      description: "Trimite imediat o flotă spre orașul selectat.",
      baseCost: 16
    },
    {
      key: "bribe",
      name: "Bribe Insiders",
      description: "Crește infiltrarea și scade apărarea orașului selectat.",
      baseCost: 12
    },
    {
      key: "blackout",
      name: "Port Blackout",
      description: "Sabotează energia și accelerează preluarea controlului.",
      baseCost: 14
    }
  ];

  const seaLinks = {
    Tokyo: ["Shanghai", "Hong Kong", "Sydney"],
    Shanghai: ["Hong Kong", "Singapore", "Tokyo"],
    Singapore: ["Mumbai", "Hong Kong", "Sydney", "Dubai"],
    Mumbai: ["Dubai", "Istanbul", "Singapore", "Cape Town"],
    "New York": ["London", "Miami", "Hamburg"],
    "Los Angeles": ["Tokyo", "Sydney", "Miami"],
    Rio: ["Miami", "Cape Town", "New York"],
    Sydney: ["Singapore", "Tokyo", "Los Angeles"],
    London: ["Hamburg", "New York", "Istanbul", "Cape Town"],
    Hamburg: ["London", "Istanbul", "New York"],
    "Cape Town": ["Dubai", "Rio", "London", "Mumbai"],
    Istanbul: ["London", "Dubai", "Mumbai", "Hamburg"],
    Dubai: ["Mumbai", "Istanbul", "Singapore", "Cape Town"],
    "Hong Kong": ["Shanghai", "Tokyo", "Singapore"],
    Miami: ["New York", "Rio", "Los Angeles"]
  };

  function mulberry32(seed) {
    let current = seed >>> 0;
    return function random() {
      current += 0x6d2b79f5;
      let value = Math.imul(current ^ current >>> 15, 1 | current);
      value ^= value + Math.imul(value ^ value >>> 7, 61 | value);
      return ((value ^ value >>> 14) >>> 0) / 4294967296;
    };
  }

  function clamp(value, min, max) {
    return Math.max(min, Math.min(max, value));
  }

  function resourceDepletion(water0, elapsedHours, blockaded) {
    return Math.max(0, water0 - 2 * elapsedHours - 3 * (blockaded ? 1 : 0));
  }

  function lanchesterLosses(military, pirates, dt) {
    return {
      militaryLoss: -0.1 * pirates * dt,
      pirateLoss: -0.1 * military * dt
    };
  }

  function populationGrowth(population, initialPopulation, resources, initialResources, mortality, dt) {
    if (initialPopulation <= 0 || initialResources <= 0) {
      return 0;
    }
    const resourceRatio = clamp(resources / initialResources, 0, 1);
    const growth = 0.02 * population * (1 - population / initialPopulation);
    const scarcity = mortality * (1 - resourceRatio) * population;
    return (growth - scarcity) * dt;
  }

  function blockadeEffectiveness(ships, defense) {
    const safeDefense = Math.max(defense, 0.000001);
    return clamp(1 - Math.exp(-0.2 * ships / safeDefense), 0, 1);
  }

  function createState() {
    const random = mulberry32(config.simulation.randomSeed);
    const cities = config.cities.map((city) => ({
      name: city.name,
      population: city.population,
      water: city.water,
      food: city.food,
      power: city.power,
      defense: city.defense,
      militaryStrength: city.defense,
      blockaded: false,
      blockadeEffectiveness: 0,
      initialPopulation: city.population,
      initialWater: city.water,
      initialFood: city.food,
      initialPower: city.power,
      crisisLogged: false,
      infiltration: 2 + random() * 4,
      control: 0,
      owner: "civilians"
    }));

    const seededCity = cities[Math.floor(random() * cities.length)];
    seededCity.infiltration = 14 + random() * 6;
    seededCity.control = 22;

    return {
      random,
      timeStepHours: config.simulation.timeStepHours,
      speedMultiplier: 2,
      currentHour: 0,
      nextSpawnHour: config.simulation.pirateSpawnIntervalHours,
      pirateCounter: 0,
      pirates: [],
      cities,
      history: {
        hours: [],
        totalPopulation: [],
        pirateShips: [],
        blockadedCities: []
      },
      hourlyExports: [],
      eventLog: ["H+000.0  Theater command online."],
      running: true,
      lastTickAt: performance.now(),
      tickAccumulator: 0,
      waveOffset: 0,
      selectedCity: "Tokyo",
      activeScreen: "overview",
      highScore: 0,
      longestSurvival: 0,
      gold: 20,
      waveLevel: 1,
      civilianTech: 1,
      upgrades: {
        fleetSize: 0,
        fastEngines: 0,
        heavyCannons: 0,
        blackMarket: 0,
        saboteurs: 0
      }
    };
  }

  let state = createState();
  let lastHudRenderAt = 0;

  function randomRange(min, max) {
    return min + (max - min) * state.random();
  }

  function randomInt(min, max) {
    return Math.floor(randomRange(min, max + 1));
  }

  function cityByName(name) {
    return state.cities.find((city) => city.name === name);
  }

  function setActiveScreen(screenKey) {
    state.activeScreen = screenKey;
    panelScreens.forEach((screen) => {
      screen.classList.toggle("active", screen.dataset.screen === screenKey);
    });
    if (panelTabs) {
      panelTabs.querySelectorAll(".panel-tab").forEach((tab) => {
        tab.classList.toggle("active", tab.dataset.screen === screenKey);
      });
    }
  }

  function projectGeoPoint(lon, lat, width, height) {
    const paddingX = width * 0.035;
    const paddingY = height * 0.07;
    const usableWidth = width - paddingX * 2;
    const usableHeight = height - paddingY * 2;
    const x = paddingX + ((lon + 180) / 360) * usableWidth;
    const y = paddingY + ((90 - lat) / 180) * usableHeight;
    return { x, y };
  }

  function logEvent(message) {
    state.eventLog.push(`H+${state.currentHour.toFixed(1).padStart(5, "0")}  ${message}`);
    state.eventLog = state.eventLog.slice(-10);
  }

  async function loadWorldMap() {
    if (worldMap.status !== "idle") {
      return;
    }
    worldMap.status = "loading";
    try {
      const response = await fetch(WORLD_GEOJSON_URL, { mode: "cors" });
      if (!response.ok) {
        throw new Error(`Map request failed with ${response.status}`);
      }
      const geoJson = await response.json();
      worldMap.features = Array.isArray(geoJson.features) ? geoJson.features : [];
      worldMap.status = "ready";
      logEvent("World coastline feed synchronized.");
      render();
    } catch (_error) {
      worldMap.status = "failed";
      logEvent("Remote world map unavailable. Using onboard fallback chart.");
    }
  }

  function readinessScore() {
    const cityAverage = state.cities.reduce((sum, city) => sum + cityHealth(city), 0) / state.cities.length;
    const piratePressure = state.pirates.reduce((sum, pirate) => sum + pirate.ships, 0);
    const infiltrationPressure = averageInfiltration() / 160;
    const pressurePenalty = clamp(piratePressure / 350 + infiltrationPressure, 0, 0.6);
    return clamp(cityAverage - pressurePenalty + 0.25, 0, 1);
  }

  function averageInfiltration() {
    return state.cities.reduce((sum, city) => sum + city.infiltration, 0) / state.cities.length;
  }

  function pirateControlledCities() {
    return state.cities.filter((city) => city.owner === "pirates");
  }

  function civilianControlledCities() {
    return state.cities.filter((city) => city.owner === "civilians");
  }

  function setCityOwner(city, nextOwner) {
    if (city.owner === nextOwner) {
      return;
    }
    city.owner = nextOwner;
    if (nextOwner === "pirates") {
      logEvent(`${city.name} a fost cucerit de pirați.`);
      state.gold += 9 + 3 * upgradeLevel("blackMarket");
    } else {
      logEvent(`${city.name} a fost recucerit de civili.`);
    }
  }

  function upgradeLevel(key) {
    return state.upgrades[key] || 0;
  }

  function upgradeCost(key) {
    const item = upgradeCatalog.find((entry) => entry.key === key);
    if (!item) {
      return 999;
    }
    return item.baseCost + upgradeLevel(key) * 6;
  }

  function currentDifficultyBand() {
    const pirateStrength = state.pirates.reduce((sum, pirate) => sum + pirate.ships, 0);
    if (pirateStrength >= 120) {
      return "Catastrophic";
    }
    if (pirateStrength >= 60) {
      return "High Alert";
    }
    if (pirateStrength >= 20) {
      return "Escalating";
    }
    return "Contained";
  }

  function hottestCities() {
    return [...state.cities]
      .sort((left, right) => {
        const leftThreat = left.blockadeEffectiveness + (1 - cityHealth(left));
        const rightThreat = right.blockadeEffectiveness + (1 - cityHealth(right));
        return rightThreat - leftThreat;
      })
      .slice(0, 3);
  }

  function totalResources(city) {
    return city.water + city.food + city.power;
  }

  function initialResources(city) {
    return city.initialWater + city.initialFood + city.initialPower;
  }

  function cityHealth(city) {
    const populationRatio = city.population / city.initialPopulation;
    const resourceRatio = totalResources(city) / initialResources(city);
    const militaryRatio = city.militaryStrength / city.defense;
    return clamp(populationRatio * 0.45 + resourceRatio * 0.4 + militaryRatio * 0.15, 0, 1);
  }

  function chooseTargetCity() {
    const totalPopulation = state.cities.reduce(
      (sum, city) => sum + city.population * (1 + city.infiltration / 80),
      0
    );
    let threshold = state.random() * totalPopulation;
    for (const city of state.cities) {
      threshold -= city.population * (1 + city.infiltration / 80);
      if (threshold <= 0) {
        return city.name;
      }
    }
    return state.cities[0].name;
  }

  function createPirateRoute(targetCity, identifier, distance) {
    const target = cityLayout[targetCity];
    const baseVector = seaApproachVectors[targetCity] || { dLon: 16, dLat: 0 };
    const jitter = ((identifier * 17) % 7) - 3;
    const scale = 0.6 + 0.55 * clamp(distance / 24, 0, 1);
    return {
      originLon: clamp(target.lon + (baseVector.dLon + jitter) * scale, -179, 179),
      originLat: clamp(target.lat + (baseVector.dLat - jitter * 0.35) * scale, -72, 82)
    };
  }

  function updatePiratePositions(dt) {
    for (const pirate of state.pirates) {
      pirate.distanceRemaining = Math.max(0, pirate.distanceRemaining - pirate.speed * dt);
    }
  }

  function updateBlockades() {
    const arrivedByCity = new Map(state.cities.map((city) => [city.name, 0]));
    for (const pirate of state.pirates) {
      if (pirate.distanceRemaining <= 0 && pirate.ships > 0) {
        arrivedByCity.set(pirate.targetCity, arrivedByCity.get(pirate.targetCity) + pirate.ships);
      }
    }

    for (const city of state.cities) {
      const wasBlockaded = city.blockaded;
      const arrivedShips = arrivedByCity.get(city.name);
      city.blockaded = arrivedShips > 0;
      city.blockadeEffectiveness = blockadeEffectiveness(arrivedShips, city.defense);
      if (city.blockaded && !wasBlockaded) {
        logEvent(`${city.name} entered blockade at ${Math.round(city.blockadeEffectiveness * 100)}% severity.`);
      }
      if (!city.blockaded && wasBlockaded) {
        logEvent(`${city.name} reopened its sea lane.`);
      }
    }
  }

  function depleteResources(dt) {
    for (const city of state.cities) {
      const sabotageBoost = 1 + 0.05 * upgradeLevel("saboteurs");
      const infiltrationPenalty = 1 + city.infiltration / 220;
      city.water = resourceDepletion(city.water, dt, city.blockaded);
      city.food = Math.max(
        0,
        city.food
          - config.simulation.foodDepletionPerHour * dt * infiltrationPenalty
          - config.simulation.foodBlockadePenalty * city.blockadeEffectiveness * sabotageBoost
      );
      city.power = Math.max(
        0,
        city.power
          - config.simulation.powerDepletionPerHour * dt * infiltrationPenalty
          - config.simulation.powerBlockadePenalty * city.blockadeEffectiveness * sabotageBoost
      );
    }
  }

  function resolveNavalCombat(dt) {
    let destroyedFleets = 0;
    const survivors = [];
    for (const pirate of state.pirates) {
      if (pirate.distanceRemaining > 0 || pirate.ships <= 0) {
        survivors.push(pirate);
        continue;
      }
      const city = cityByName(pirate.targetCity);
      const pirateWeapons = 1 + 0.16 * upgradeLevel("heavyCannons");
      const civilianWeapons = 1 + 0.12 * state.civilianTech;
      const { militaryLoss, pirateLoss } = lanchesterLosses(city.militaryStrength * pirateWeapons, pirate.ships * civilianWeapons, dt);
      const militaryBefore = city.militaryStrength;
      city.militaryStrength = Math.max(0, city.militaryStrength + militaryLoss);
      pirate.ships = Math.max(0, pirate.ships + pirateLoss);
      if (militaryBefore > 0 && city.militaryStrength === 0) {
        logEvent(`${city.name} harbor guns have fallen silent.`);
      }
      if (pirate.ships > 0) {
        survivors.push(pirate);
      } else {
        destroyedFleets += 1;
        logEvent(`Fleet ${pirate.id} was sunk off ${city.name}.`);
      }
    }
    state.pirates = survivors;
    return destroyedFleets;
  }

  function spreadPirateNetwork(dt) {
    const nextValues = new Map();
    for (const city of state.cities) {
      const directPressure = city.blockadeEffectiveness * 2.4 + (city.blockaded ? 1.8 : 0.5);
      const incomingPressure = state.pirates
        .filter((pirate) => pirate.targetCity === city.name)
        .reduce((sum, pirate) => sum + pirate.ships, 0) / 80;
      const neighbors = seaLinks[city.name] || [];
      const spread = neighbors.reduce((sum, neighborName) => {
        const neighbor = cityByName(neighborName);
        return sum + (neighbor ? neighbor.infiltration : 0);
      }, 0) / Math.max(1, neighbors.length);
      const surveillanceMitigation = 0.1 * state.civilianTech;
      const drift = 0.12 + directPressure + incomingPressure + spread / 30 - surveillanceMitigation;
      const cooling = city.blockaded ? 0 : 0.04 * state.civilianTech;
      nextValues.set(city.name, clamp(city.infiltration + (drift - cooling) * dt, 0, 100));
    }

    for (const city of state.cities) {
      city.infiltration = nextValues.get(city.name);
    }
  }

  function updateCityControlFront(dt) {
    for (const city of state.cities) {
      const incomingShips = state.pirates
        .filter((pirate) => pirate.targetCity === city.name)
        .reduce((sum, pirate) => sum + pirate.ships, 0);
      const piratePressure =
        city.blockadeEffectiveness * 26
        + incomingShips / 6
        + city.infiltration * 0.28
        + 2.2 * upgradeLevel("heavyCannons")
        + 1.4 * upgradeLevel("fleetSize");
      const civilianStrength =
        (city.militaryStrength / Math.max(1, city.defense)) * 14
        + state.civilianTech * 2.8;
      const delta = (piratePressure - civilianStrength) * 0.05 * dt;
      city.control = clamp(city.control + delta, 0, 100);

      if (city.control >= 65) {
        setCityOwner(city, "pirates");
      } else if (city.control <= 35) {
        setCityOwner(city, "civilians");
      }
    }
  }

  function updateCivilianTech(dt) {
    const civilianCities = civilianControlledCities().length;
    const gain = dt * (0.015 + civilianCities / 55 + state.waveLevel * 0.004);
    const before = Math.floor(state.civilianTech);
    state.civilianTech = clamp(state.civilianTech + gain, 1, 12);
    const after = Math.floor(state.civilianTech);
    if (after > before) {
      logEvent(`Civilii au avansat tehnologic la nivelul ${after}.`);
    }
  }

  function generateGold(dt, destroyedFleets) {
    const controlled = pirateControlledCities().length;
    const gain = dt * (0.8 + controlled * (1.1 + 0.2 * upgradeLevel("blackMarket")) + destroyedFleets * 0.9);
    state.gold += gain;

    const lootChance = 0.025 * dt * (1 + 0.2 * upgradeLevel("blackMarket"));
    if (state.random() < lootChance) {
      const loot = 6 + Math.floor(state.random() * 8);
      state.gold += loot;
      logEvent(`Căpitanii au obținut pradă: +${loot} aur.`);
    }
  }

  function updatePopulations(dt) {
    for (const city of state.cities) {
      const previousPopulation = city.population;
      const mortalityModifier = Math.max(0.45, 1 - 0.08 * upgradeLevel("blackMarket"));
      const delta = populationGrowth(
        city.population,
        city.initialPopulation,
        totalResources(city),
        initialResources(city),
        config.simulation.mortalityRate * mortalityModifier * (1 + city.infiltration / 180),
        dt
      );
      city.population = Math.max(0, city.population + delta);
      const crisisThreshold = Math.max(1, city.initialPopulation * 0.4);
      if (!city.crisisLogged && previousPopulation >= crisisThreshold && city.population < crisisThreshold) {
        city.crisisLogged = true;
        logEvent(`${city.name} has entered a civilian emergency.`);
      }
    }
  }

  function spawnPirates() {
    while (state.currentHour >= state.nextSpawnHour) {
      state.pirateCounter += 1;
      const targetCity = chooseTargetCity();
      const waveMultiplier = 1 + state.waveLevel * 0.16 + averageInfiltration() / 200;
      const doctrineBoost = 1 + 0.16 * upgradeLevel("fleetSize");
      const ships = Math.round(
        randomInt(config.simulation.pirateShipRange[0], config.simulation.pirateShipRange[1]) * waveMultiplier * doctrineBoost
      );
      const distance = randomRange(config.simulation.pirateDistanceRange[0], config.simulation.pirateDistanceRange[1]);
      const speed = randomRange(config.simulation.pirateSpeedRange[0], config.simulation.pirateSpeedRange[1]) * (1 + 0.12 * upgradeLevel("fastEngines"));
      const route = createPirateRoute(targetCity, state.pirateCounter, distance);
      state.pirates.push({
        id: state.pirateCounter,
        targetCity,
        ships,
        distanceRemaining: distance,
        initialDistance: distance,
        speed,
        originLon: route.originLon,
        originLat: route.originLat
      });
      logEvent(`Fleet ${state.pirateCounter} sighted on approach to ${targetCity} with ${ships} ships.`);
      const enginePressure = 0.22 * upgradeLevel("fastEngines");
      const adaptiveInterval = Math.max(1.2, config.simulation.pirateSpawnIntervalHours - state.waveLevel * 0.28 - enginePressure);
      state.nextSpawnHour += adaptiveInterval;
    }
  }

  function recordHistory() {
    state.history.hours.push(state.currentHour);
    state.history.totalPopulation.push(state.cities.reduce((sum, city) => sum + city.population, 0));
    state.history.pirateShips.push(state.pirates.reduce((sum, pirate) => sum + pirate.ships, 0));
    state.history.blockadedCities.push(state.cities.filter((city) => city.blockaded).length);

    const snapshot = state.cities.map((city) => {
      const arrived = state.pirates
        .filter((pirate) => pirate.targetCity === city.name && pirate.distanceRemaining <= 0)
        .reduce((sum, pirate) => sum + pirate.ships, 0);
      const enRoute = state.pirates
        .filter((pirate) => pirate.targetCity === city.name && pirate.distanceRemaining > 0)
        .reduce((sum, pirate) => sum + pirate.ships, 0);

      return {
        simulation_hour: state.currentHour.toFixed(2),
        city: city.name,
        population: city.population.toFixed(2),
        water: city.water.toFixed(2),
        food: city.food.toFixed(2),
        power: city.power.toFixed(2),
        defense: city.defense.toFixed(2),
        military_strength: city.militaryStrength.toFixed(2),
        blockaded: city.blockaded,
        blockade_effectiveness: city.blockadeEffectiveness.toFixed(4),
        pirate_ships_arrived: arrived.toFixed(2),
        pirate_ships_en_route: enRoute.toFixed(2)
      };
    });

    state.hourlyExports.push(...snapshot);
    localStorage.setItem("coastal-siege-export", JSON.stringify(state.hourlyExports));
  }

  function simulationStep() {
    const dt = state.timeStepHours;
    updatePiratePositions(dt);
    updateBlockades();
    spreadPirateNetwork(dt);
    depleteResources(dt);
    const destroyedFleets = resolveNavalCombat(dt);
    updateCityControlFront(dt);
    updateCivilianTech(dt);
    updatePopulations(dt);
    generateGold(dt, destroyedFleets);
    state.currentHour += dt;
    state.waveLevel = 1 + Math.floor(state.currentHour / 30);
    spawnPirates();
    recordHistory();
    state.longestSurvival = Math.max(state.longestSurvival, state.currentHour);
    state.highScore = Math.max(state.highScore, Math.round(readinessScore() * 1000 + state.currentHour * 8));
  }

  function drawBackground(width, height) {
    const gradient = battlefieldContext.createLinearGradient(0, 0, width, height);
    gradient.addColorStop(0, "#22111a");
    gradient.addColorStop(0.52, "#110b13");
    gradient.addColorStop(1, "#06080d");
    battlefieldContext.fillStyle = gradient;
    battlefieldContext.fillRect(0, 0, width, height);

    battlefieldContext.save();
    battlefieldContext.globalAlpha = 0.18;
    for (let row = 0; row < 12; row += 1) {
      const y = (row / 12) * height;
      battlefieldContext.beginPath();
      for (let x = 0; x <= width; x += 16) {
        const wave = Math.sin((x / 70) + state.waveOffset + row * 0.5) * 6;
        if (x === 0) {
          battlefieldContext.moveTo(x, y + wave);
        } else {
          battlefieldContext.lineTo(x, y + wave);
        }
      }
      battlefieldContext.strokeStyle = "#7a2f44";
      battlefieldContext.lineWidth = 1;
      battlefieldContext.stroke();
    }
    battlefieldContext.restore();

    battlefieldContext.strokeStyle = "rgba(255,255,255,0.08)";
    battlefieldContext.lineWidth = 1;
    for (let lon = -150; lon <= 150; lon += 30) {
      const start = projectGeoPoint(lon, -60, width, height);
      const end = projectGeoPoint(lon, 80, width, height);
      battlefieldContext.beginPath();
      battlefieldContext.moveTo(start.x, start.y);
      battlefieldContext.lineTo(end.x, end.y);
      battlefieldContext.stroke();
    }
    for (let lat = -60; lat <= 60; lat += 30) {
      const start = projectGeoPoint(-180, lat, width, height);
      const end = projectGeoPoint(180, lat, width, height);
      battlefieldContext.beginPath();
      battlefieldContext.moveTo(start.x, start.y);
      battlefieldContext.lineTo(end.x, end.y);
      battlefieldContext.stroke();
    }
  }

  function drawLand(width, height) {
    if (worldMap.features && worldMap.features.length) {
      drawGeoJsonLand(width, height);
      return;
    }

    battlefieldContext.fillStyle = "#284b3f";
    battlefieldContext.strokeStyle = "rgba(229, 209, 156, 0.5)";
    battlefieldContext.lineWidth = 2;
    for (const polygon of landMasses) {
      battlefieldContext.beginPath();
      polygon.forEach((point, index) => {
        const projected = projectGeoPoint(point.lon, point.lat, width, height);
        const px = projected.x;
        const py = projected.y;
        if (index === 0) {
          battlefieldContext.moveTo(px, py);
        } else {
          battlefieldContext.lineTo(px, py);
        }
      });
      battlefieldContext.closePath();
      battlefieldContext.fill();
      battlefieldContext.stroke();
    }
  }

  function drawGeoJsonLand(width, height) {
    battlefieldContext.fillStyle = "#284b3f";
    battlefieldContext.strokeStyle = "rgba(229, 209, 156, 0.28)";
    battlefieldContext.lineWidth = 0.9;

    for (const feature of worldMap.features) {
      if (!feature || !feature.geometry) {
        continue;
      }
      const { type, coordinates } = feature.geometry;
      if (type === "Polygon") {
        drawGeoJsonPolygon(coordinates, width, height);
        continue;
      }
      if (type === "MultiPolygon") {
        for (const polygon of coordinates) {
          drawGeoJsonPolygon(polygon, width, height);
        }
      }
    }
  }

  function drawGeoJsonPolygon(rings, width, height) {
    if (!Array.isArray(rings) || !rings.length) {
      return;
    }

    battlefieldContext.beginPath();
    for (const ring of rings) {
      if (!Array.isArray(ring) || !ring.length) {
        continue;
      }
      ring.forEach((point, index) => {
        const projected = projectGeoPoint(point[0], point[1], width, height);
        if (index === 0) {
          battlefieldContext.moveTo(projected.x, projected.y);
        } else {
          battlefieldContext.lineTo(projected.x, projected.y);
        }
      });
      battlefieldContext.closePath();
    }
    battlefieldContext.fill();
    battlefieldContext.stroke();
  }

  function drawCity(city, width, height) {
    const location = cityLayout[city.name];
    const projected = projectGeoPoint(location.lon, location.lat, width, height);
    const x = projected.x;
    const y = projected.y;
    const health = cityHealth(city);
    const radius = 7 + 10 * (city.population / city.initialPopulation);
    const color = city.blockaded ? "#ff4f66" : health > 0.7 ? "#7ae0b9" : health > 0.45 ? "#dca15d" : "#bf2942";
    const isSelected = state.selectedCity === city.name;

    if (city.blockaded) {
      battlefieldContext.beginPath();
      battlefieldContext.arc(x, y, radius + 10 + city.blockadeEffectiveness * 18, 0, Math.PI * 2);
      battlefieldContext.fillStyle = "rgba(255, 79, 102, 0.16)";
      battlefieldContext.fill();
    }

    if (isSelected) {
      battlefieldContext.beginPath();
      battlefieldContext.arc(x, y, radius + 18 + Math.sin(state.waveOffset * 2.5) * 2, 0, Math.PI * 2);
      battlefieldContext.strokeStyle = "rgba(124, 108, 245, 0.95)";
      battlefieldContext.lineWidth = 2;
      battlefieldContext.stroke();
    }

    battlefieldContext.beginPath();
    battlefieldContext.arc(x, y, radius, 0, Math.PI * 2);
    battlefieldContext.fillStyle = color;
    battlefieldContext.fill();
    battlefieldContext.strokeStyle = "rgba(255, 255, 255, 0.65)";
    battlefieldContext.lineWidth = 2;
    battlefieldContext.stroke();

    battlefieldContext.fillStyle = "#eff7f3";
    battlefieldContext.font = '600 14px "Rajdhani", sans-serif';
    battlefieldContext.fillText(city.name, x + 12, y - 10);
    if (city.blockaded) {
      battlefieldContext.fillStyle = "rgba(255, 79, 102, 0.94)";
      battlefieldContext.font = '700 11px "Rajdhani", sans-serif';
      battlefieldContext.fillText("BLOCKADE", x + 12, y + 6);
    }
  }

  function drawShip(x, y, angle, scale, color) {
    battlefieldContext.save();
    battlefieldContext.translate(x, y);
    battlefieldContext.rotate(angle);

    battlefieldContext.fillStyle = color;
    battlefieldContext.beginPath();
    battlefieldContext.moveTo(0, -7 * scale);
    battlefieldContext.lineTo(12 * scale, 0);
    battlefieldContext.lineTo(0, 7 * scale);
    battlefieldContext.lineTo(-10 * scale, 0);
    battlefieldContext.closePath();
    battlefieldContext.fill();

    battlefieldContext.strokeStyle = "rgba(255,255,255,0.6)";
    battlefieldContext.lineWidth = 1.4;
    battlefieldContext.beginPath();
    battlefieldContext.moveTo(-2 * scale, -5 * scale);
    battlefieldContext.lineTo(-2 * scale, 5 * scale);
    battlefieldContext.stroke();

    battlefieldContext.fillStyle = "rgba(247, 243, 232, 0.9)";
    battlefieldContext.beginPath();
    battlefieldContext.moveTo(-2 * scale, -5 * scale);
    battlefieldContext.lineTo(5 * scale, -1 * scale);
    battlefieldContext.lineTo(-2 * scale, 0);
    battlefieldContext.closePath();
    battlefieldContext.fill();
    battlefieldContext.restore();
  }

  function drawPirates(width, height) {
    for (const pirate of state.pirates) {
      const target = cityLayout[pirate.targetCity];
      const targetProjected = projectGeoPoint(target.lon, target.lat, width, height);
      const targetX = targetProjected.x;
      const targetY = targetProjected.y;
      const progress = pirate.initialDistance <= 0 ? 1 : 1 - pirate.distanceRemaining / pirate.initialDistance;
      const originProjected = projectGeoPoint(pirate.originLon, pirate.originLat, width, height);
      const startX = originProjected.x;
      const startY = originProjected.y;
      const x = startX + (targetX - startX) * progress;
      const y = startY + (targetY - startY) * progress;

      battlefieldContext.strokeStyle = "rgba(255, 173, 96, 0.18)";
      battlefieldContext.lineWidth = 1.2;
      battlefieldContext.beginPath();
      battlefieldContext.moveTo(startX, startY);
      battlefieldContext.lineTo(targetX, targetY);
      battlefieldContext.stroke();

      const angle = Math.atan2(targetY - startY, targetX - startX);
      drawShip(x, y, angle, clamp(0.75 + pirate.ships / 32, 0.75, 1.5), "#c8374d");
      battlefieldContext.fillStyle = "#f7d9d0";
      battlefieldContext.font = '600 12px "Rajdhani", sans-serif';
      battlefieldContext.fillText(String(Math.round(pirate.ships)), x + 10, y + 4);
    }
  }

  function renderMap() {
    const width = battlefield.clientWidth * window.devicePixelRatio;
    const height = battlefield.clientHeight * window.devicePixelRatio;
    if (battlefield.width !== width || battlefield.height !== height) {
      battlefield.width = width;
      battlefield.height = height;
    }

    battlefieldContext.setTransform(1, 0, 0, 1, 0, 0);
    battlefieldContext.scale(window.devicePixelRatio, window.devicePixelRatio);
    const cssWidth = battlefield.clientWidth;
    const cssHeight = battlefield.clientHeight;

    drawBackground(cssWidth, cssHeight);
    drawLand(cssWidth, cssHeight);
    drawPirates(cssWidth, cssHeight);
    state.cities.forEach((city) => drawCity(city, cssWidth, cssHeight));

    battlefieldContext.fillStyle = "rgba(4, 14, 19, 0.65)";
    battlefieldContext.fillRect(18, 18, 240, 90);
    battlefieldContext.strokeStyle = "rgba(255,255,255,0.16)";
    battlefieldContext.strokeRect(18, 18, 240, 90);
    battlefieldContext.fillStyle = "#dca15d";
    battlefieldContext.font = '700 15px "Cinzel", serif';
    battlefieldContext.fillText("Naval Theater Board", 34, 46);
    battlefieldContext.fillStyle = "#dbe9ea";
    battlefieldContext.font = '600 14px "Rajdhani", sans-serif';
    battlefieldContext.fillText(`Sim Hour: ${state.currentHour.toFixed(1)}`, 34, 70);
    battlefieldContext.fillText(`Pirate Fleets: ${state.pirates.length}`, 34, 92);

    const score = Math.round(readinessScore() * 1000 + state.currentHour * 8);
    battlefieldContext.fillStyle = "rgba(4, 14, 19, 0.72)";
    battlefieldContext.fillRect(cssWidth - 220, 18, 188, 90);
    battlefieldContext.strokeStyle = "rgba(255,255,255,0.16)";
    battlefieldContext.strokeRect(cssWidth - 220, 18, 188, 90);
    battlefieldContext.fillStyle = "#ff4f66";
    battlefieldContext.font = '700 15px "Cinzel", serif';
    battlefieldContext.fillText("Campaign Score", cssWidth - 202, 46);
    battlefieldContext.fillStyle = "#f0f6f5";
    battlefieldContext.font = '700 22px "Rajdhani", sans-serif';
    battlefieldContext.fillText(score.toLocaleString(), cssWidth - 202, 80);
  }

  function drawLineChart(context, canvas, values, color, fillColor, label) {
    const width = canvas.width;
    const height = canvas.height;
    context.clearRect(0, 0, width, height);

    const gradient = context.createLinearGradient(0, 0, width, height);
    gradient.addColorStop(0, "rgba(255,255,255,0.06)");
    gradient.addColorStop(1, "rgba(255,255,255,0.01)");
    context.fillStyle = gradient;
    context.fillRect(0, 0, width, height);

    context.strokeStyle = "rgba(255,255,255,0.08)";
    context.lineWidth = 1;
    for (let row = 1; row < 4; row += 1) {
      context.beginPath();
      context.moveTo(0, (height / 4) * row);
      context.lineTo(width, (height / 4) * row);
      context.stroke();
    }

    if (values.length < 2) {
      context.fillStyle = "#dbe9ea";
      context.font = '600 13px "Rajdhani", sans-serif';
      context.fillText(label, 16, 24);
      return;
    }

    const windowValues = values.slice(-40);
    const minValue = Math.min(...windowValues);
    const maxValue = Math.max(...windowValues);
    const span = Math.max(1, maxValue - minValue);
    const stepX = width / Math.max(1, windowValues.length - 1);

    context.beginPath();
    windowValues.forEach((value, index) => {
      const x = index * stepX;
      const y = height - 22 - ((value - minValue) / span) * (height - 48);
      if (index === 0) {
        context.moveTo(x, y);
      } else {
        context.lineTo(x, y);
      }
    });
    context.strokeStyle = color;
    context.lineWidth = 2.4;
    context.stroke();

    context.lineTo(width, height - 18);
    context.lineTo(0, height - 18);
    context.closePath();
    context.fillStyle = fillColor;
    context.fill();

    context.fillStyle = "#dbe9ea";
    context.font = '600 13px "Rajdhani", sans-serif';
    context.fillText(label, 16, 22);
    context.fillText(`Now ${windowValues[windowValues.length - 1].toFixed(0)}`, 16, height - 12);
  }

  function statCard(label, value, caption = "") {
    return `<div class="stat"><div class="stat-label">${label}</div><div class="stat-value">${value}</div>${caption ? `<div class="stat-caption">${caption}</div>` : ""}</div>`;
  }

  function buyUpgrade(key) {
    const item = upgradeCatalog.find((entry) => entry.key === key);
    if (!item) {
      return;
    }
    const currentLevel = upgradeLevel(key);
    if (currentLevel >= item.maxLevel) {
      return;
    }
    const cost = upgradeCost(key);
    if (state.gold < cost) {
      logEvent(`Aur insuficient pentru ${item.name}. Necesare: ${cost}.`);
      return;
    }
    state.gold -= cost;
    state.upgrades[key] = currentLevel + 1;
    logEvent(`${item.name} upgraded to level ${state.upgrades[key]}.`);
    render();
  }

  function operationCost(operationKey) {
    const operation = operationsCatalog.find((item) => item.key === operationKey);
    if (!operation) {
      return 999;
    }
    return operation.baseCost + state.waveLevel * 2;
  }

  function runOperation(operationKey) {
    const city = cityByName(state.selectedCity);
    if (!city) {
      return;
    }
    const cost = operationCost(operationKey);
    if (state.gold < cost) {
      logEvent(`Aur insuficient pentru operațiunea ${operationKey}. Cost: ${cost}.`);
      return;
    }
    state.gold -= cost;

    if (operationKey === "raid") {
      state.pirateCounter += 1;
      const ships = Math.round(14 + state.waveLevel * 2 + upgradeLevel("fleetSize") * 3);
      const distance = randomRange(4, 10);
      const speed = randomRange(2.2, 4.8) * (1 + 0.1 * upgradeLevel("fastEngines"));
      const route = createPirateRoute(city.name, state.pirateCounter, distance);
      state.pirates.push({
        id: state.pirateCounter,
        targetCity: city.name,
        ships,
        distanceRemaining: distance,
        initialDistance: distance,
        speed,
        originLon: route.originLon,
        originLat: route.originLat
      });
      city.infiltration = clamp(city.infiltration + 6, 0, 100);
      logEvent(`Raid lansat asupra ${city.name} (${ships} corăbii).`);
    } else if (operationKey === "bribe") {
      city.infiltration = clamp(city.infiltration + 14 + 2 * upgradeLevel("blackMarket"), 0, 100);
      city.militaryStrength = Math.max(0, city.militaryStrength - 8 - 4 * upgradeLevel("saboteurs"));
      city.control = clamp(city.control + 7, 0, 100);
      logEvent(`Insiderii din ${city.name} au fost cumpărați.`);
    } else if (operationKey === "blackout") {
      city.power = Math.max(0, city.power - 90 - 22 * upgradeLevel("saboteurs"));
      city.water = Math.max(0, city.water - 26);
      city.control = clamp(city.control + 11, 0, 100);
      city.blockaded = true;
      logEvent(`Blackout executat în ${city.name}.`);
    }

    render();
  }

  function renderMissionLayer(totalPopulation, avgHealth) {
    const readiness = readinessScore();
    missionMetrics.innerHTML = [
      statCard("Campaign Score", state.highScore.toLocaleString(), "Higher is better"),
      statCard("Longest Run", `${state.longestSurvival.toFixed(0)}h`, "Endless operation"),
      statCard("Threat Stage", `Wave ${state.waveLevel}`, currentDifficultyBand())
    ].join("");

    statusRibbon.innerHTML = [
      { label: "Readiness", value: `${Math.round(readiness * 100)}%`, alert: readiness < 0.55 },
      { label: "Population", value: Math.round(totalPopulation).toLocaleString(), alert: avgHealth < 0.5 },
      { label: "Control", value: `${pirateControlledCities().length}/15`, alert: pirateControlledCities().length < 5 && state.currentHour > 30 }
    ].map((chip) => `
      <div class="status-chip ${chip.alert ? "alert" : ""}">
        <div class="stat-label">${chip.label}</div>
        <div class="stat-value">${chip.value}</div>
      </div>
    `).join("");

    hotspotTray.innerHTML = hottestCities().map((city) => {
      const risk = Math.round((city.blockadeEffectiveness + (1 - cityHealth(city))) * 50);
      return `<button class="hotspot-pill ${risk > 45 ? "critical" : ""}" data-city="${city.name}">${city.name} ${risk}%</button>`;
    }).join("");
  }

  function renderHud() {
    const totalPopulation = state.cities.reduce((sum, city) => sum + city.population, 0);
    const blockadedCities = state.cities.filter((city) => city.blockaded).length;
    const totalPirates = state.pirates.reduce((sum, pirate) => sum + pirate.ships, 0);
    const avgHealth = state.cities.reduce((sum, city) => sum + cityHealth(city), 0) / state.cities.length;
    const score = Math.round(readinessScore() * 1000 + state.currentHour * 8 + pirateControlledCities().length * 120);
    const criticalCities = [...state.cities]
      .sort((left, right) => {
        const leftThreat = left.blockadeEffectiveness + (1 - cityHealth(left));
        const rightThreat = right.blockadeEffectiveness + (1 - cityHealth(right));
        return rightThreat - leftThreat;
      })
      .slice(0, 6);
    const selected = cityByName(state.selectedCity) || criticalCities[0] || state.cities[0];

    renderMissionLayer(totalPopulation, avgHealth);

    headlineStats.innerHTML = [
      statCard("Sim Time", `H+${state.currentHour.toFixed(1)}`, state.running ? "Live" : "Paused"),
      statCard("Population", Math.round(totalPopulation).toLocaleString(), `${Math.round(avgHealth * 100)}% civilian health`),
      statCard("Pirate Control", `${pirateControlledCities().length}/15`, currentDifficultyBand()),
      statCard("Fleet Strength", Math.round(totalPirates).toString(), `Score ${score.toLocaleString()}`)
    ].join("");

    snapshotCards.innerHTML = [
      statCard("Civilian Status", `${Math.round(avgHealth * 100)}%`, avgHealth < 0.5 ? "Critical" : "Holding"),
      statCard("Fleets Afloat", String(state.pirates.length), `${currentDifficultyBand()} waters`),
      statCard("Pirate Gold", `${Math.floor(state.gold)}`, "Spend pe upgrade/abilități"),
      statCard("Civilian Tech", `${state.civilianTech.toFixed(1)}`, "Arme moderne"),
      statCard("Playback", `${state.speedMultiplier.toFixed(1)}x`, state.running ? "Running" : "Standby")
    ].join("");

    featuredCity.innerHTML = `
      <h3>${selected.name}</h3>
      <p>${selected.blockaded ? "Sea lanes compromised. Command attention required." : "Still operational, but increasingly exposed to future waves."}</p>
      <div class="featured-grid">
        ${statCard("Threat", `${Math.round(selected.blockadeEffectiveness * 100)}%`)}
        ${statCard("Defense", `${Math.round(selected.militaryStrength)}`)}
        ${statCard("Population", Math.round(selected.population).toLocaleString())}
        ${statCard("Control", `${Math.round(selected.control)}%`)}
      </div>
      <div class="featured-meter"><span style="width:${Math.round(cityHealth(selected) * 100)}%"></span></div>
    `;

    pressurePanel.innerHTML = `
      <div class="pressure-card">
        <div class="stat-label">Global Pirate Network</div>
        <div class="stat-value">${Math.round(averageInfiltration())}%</div>
        <div class="pressure-bar"><span style="width:${Math.round(averageInfiltration())}%"></span></div>
      </div>
      <div class="pressure-card">
        <div class="stat-label">Current Wave</div>
        <div class="stat-value">${state.waveLevel}</div>
        <div class="stat-caption">${currentDifficultyBand()} escalation</div>
      </div>
      <div class="pressure-card">
        <div class="stat-label">Civilian Weapons</div>
        <div class="stat-value">${state.civilianTech.toFixed(1)}</div>
        <div class="stat-caption">Dacă nu-ți crești armele, pierzi orașe</div>
      </div>
    `;

    upgradeLab.innerHTML = upgradeCatalog.map((item) => {
      const level = upgradeLevel(item.key);
      const maxed = level >= item.maxLevel;
      const cost = upgradeCost(item.key);
      const canBuy = !maxed && state.gold >= cost;
      return `
        <article class="upgrade-card">
          <h4>${item.name}</h4>
          <p>${item.description}</p>
          <div class="upgrade-row">
            <span class="city-meta">Lvl ${level}/${item.maxLevel} • ${maxed ? "MAX" : `${cost} gold`}</span>
            <button class="upgrade-buy" data-upgrade="${item.key}" ${canBuy ? "" : "disabled"}>${maxed ? "Maxed" : "Upgrade"}</button>
          </div>
        </article>
      `;
    }).join("");

    operationsPanel.innerHTML = operationsCatalog.map((operation) => {
      const cost = operationCost(operation.key);
      const canUse = state.gold >= cost;
      return `
        <article class="operation-card">
          <h4>${operation.name}</h4>
          <p>${operation.description}</p>
          <div class="operation-actions">
            <span class="city-meta">Cost: ${cost} gold</span>
            <button class="operation-trigger" data-operation="${operation.key}" ${canUse ? "" : "disabled"}>Execute</button>
          </div>
        </article>
      `;
    }).join("");

    cityStatus.innerHTML = criticalCities.map((city) => {
      const waterPct = Math.round((city.water / city.initialWater) * 100);
      const foodPct = Math.round((city.food / city.initialFood) * 100);
      const powerPct = Math.round((city.power / city.initialPower) * 100);
      const threat = Math.round(city.blockadeEffectiveness * 100);
      return `
        <article class="city-row" data-city="${city.name}">
          <header>
            <strong>${city.name}</strong>
            <span class="city-meta">Threat ${threat}% • Control ${Math.round(city.control)}%</span>
          </header>
          <div class="city-meta">${city.owner === "pirates" ? "PIRATE" : "CIVILIAN"} | Pop ${Math.round(city.population).toLocaleString()} | Defense ${Math.round(city.militaryStrength)}</div>
          <div class="resource-bars">
            <div class="bar"><span style="width:${clamp(waterPct, 0, 100)}%; background:#7ae0b9"></span></div>
            <div class="bar"><span style="width:${clamp(foodPct, 0, 100)}%; background:#9ad85d"></span></div>
            <div class="bar"><span style="width:${clamp(powerPct, 0, 100)}%; background:#dca15d"></span></div>
          </div>
        </article>`;
    }).join("");

    eventLog.innerHTML = state.eventLog.slice().reverse().map((line) => `<div class="event-line">${line}</div>`).join("");

    drawLineChart(populationContext, populationChart, state.history.totalPopulation, "#7ae0b9", "rgba(122, 224, 185, 0.12)", "Population Curve");
    drawLineChart(threatContext, threatChart, state.history.pirateShips, "#ff4f66", "rgba(255, 79, 102, 0.14)", "Threat Curve");

    pauseButton.textContent = state.running ? "Pause" : "Resume";
    mobilePauseButton.textContent = state.running ? "Pause" : "Resume";
    fullscreenButton.textContent = document.fullscreenElement ? "Windowed" : "Full Screen";
    mobileFullscreenButton.textContent = document.fullscreenElement ? "Exit" : "Full";
  }

  function render() {
    renderMap();
    renderHud();
    lastHudRenderAt = performance.now();
  }

  function setupDelegatedInteractions() {
    if (panelTabs) {
      panelTabs.addEventListener("click", (event) => {
        const button = event.target.closest(".panel-tab");
        if (!button) {
          return;
        }
        setActiveScreen(button.dataset.screen);
      });
    }

    hotspotTray.addEventListener("click", (event) => {
      const button = event.target.closest("[data-city]");
      if (!button) {
        return;
      }
      state.selectedCity = button.dataset.city;
      setActiveScreen("city");
      renderHud();
    });

    cityStatus.addEventListener("click", (event) => {
      const row = event.target.closest("[data-city]");
      if (!row) {
        return;
      }
      state.selectedCity = row.dataset.city;
      setActiveScreen("city");
      renderHud();
    });

    upgradeLab.addEventListener("pointerdown", (event) => {
      const button = event.target.closest("[data-upgrade]");
      if (!button || button.disabled) {
        return;
      }
      event.preventDefault();
      buyUpgrade(button.dataset.upgrade);
    });

    operationsPanel.addEventListener("pointerdown", (event) => {
      const button = event.target.closest("[data-operation]");
      if (!button || button.disabled) {
        return;
      }
      event.preventDefault();
      runOperation(button.dataset.operation);
    });
  }

  function downloadCsv() {
    if (!state.hourlyExports.length) {
      return;
    }
    const headers = Object.keys(state.hourlyExports[0]);
    const rows = [headers.join(",")].concat(
      state.hourlyExports.map((entry) => headers.map((header) => JSON.stringify(entry[header])).join(","))
    );
    const blob = new Blob([rows.join("\n")], { type: "text/csv;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = `coastal_siege_browser_${Date.now()}.csv`;
    anchor.click();
    URL.revokeObjectURL(url);
  }

  function resetSimulation() {
    state = createState();
    recordHistory();
    render();
  }

  async function toggleFullscreen() {
    try {
      if (document.fullscreenElement) {
        await document.exitFullscreen();
      } else {
        await document.documentElement.requestFullscreen();
      }
    } catch (_error) {
      return;
    }
    document.body.classList.toggle("fullscreen-mode", Boolean(document.fullscreenElement));
    resizeCharts();
    render();
  }

  function resizeCharts() {
    const ratio = window.devicePixelRatio || 1;
    [populationChart, threatChart].forEach((canvas) => {
      const width = canvas.clientWidth;
      const height = canvas.clientHeight;
      canvas.width = Math.max(1, Math.round(width * ratio));
      canvas.height = Math.max(1, Math.round(height * ratio));
      const context = canvas.getContext("2d");
      context.setTransform(ratio, 0, 0, ratio, 0, 0);
    });
  }

  function animationFrame(now) {
    const delay = Math.max(0.04, config.simulation.realTimeDelaySeconds / state.speedMultiplier);
    const elapsed = (now - state.lastTickAt) / 1000;
    state.lastTickAt = now;
    state.waveOffset += elapsed * 1.2;

    let stepped = false;
    if (state.running) {
      state.tickAccumulator += elapsed;
      while (state.tickAccumulator >= delay) {
        simulationStep();
        state.tickAccumulator -= delay;
        stepped = true;
      }
    }

    renderMap();
    if (stepped || now - lastHudRenderAt >= 250) {
      renderHud();
      lastHudRenderAt = now;
    }
    window.requestAnimationFrame(animationFrame);
  }

  pauseButton.addEventListener("click", () => {
    state.running = !state.running;
    renderHud();
  });
  mobilePauseButton.addEventListener("click", () => {
    state.running = !state.running;
    renderHud();
  });

  resetButton.addEventListener("click", resetSimulation);
  mobileResetButton.addEventListener("click", resetSimulation);
  downloadButton.addEventListener("click", downloadCsv);
  mobileExportButton.addEventListener("click", downloadCsv);
  fullscreenButton.addEventListener("click", toggleFullscreen);
  mobileFullscreenButton.addEventListener("click", toggleFullscreen);

  stepInput.addEventListener("input", (event) => {
    state.timeStepHours = Number(event.target.value);
    stepValue.textContent = `${state.timeStepHours.toFixed(2)}h`;
    renderHud();
    lastHudRenderAt = performance.now();
  });

  speedInput.addEventListener("input", (event) => {
    state.speedMultiplier = Number(event.target.value);
    speedValue.textContent = `${state.speedMultiplier.toFixed(1)}x`;
  });

  window.addEventListener("keydown", (event) => {
    if (event.code === "Space") {
      event.preventDefault();
      state.running = !state.running;
    }
    if (event.key.toLowerCase() === "r") {
      resetSimulation();
    }
  });

  window.addEventListener("resize", () => {
    resizeCharts();
    render();
  });

  document.addEventListener("fullscreenchange", () => {
    document.body.classList.toggle("fullscreen-mode", Boolean(document.fullscreenElement));
    resizeCharts();
    render();
  });

  resizeCharts();
  setupDelegatedInteractions();
  setActiveScreen(state.activeScreen);
  stepValue.textContent = `${state.timeStepHours.toFixed(2)}h`;
  speedValue.textContent = `${state.speedMultiplier.toFixed(1)}x`;
  recordHistory();
  render();
  loadWorldMap();
  window.requestAnimationFrame(animationFrame);
})();