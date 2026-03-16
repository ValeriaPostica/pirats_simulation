window.COASTAL_SIEGE_CONFIG = {
  simulation: {
    timeStepHours: 1,
    totalHours: 240,
    realTimeDelaySeconds: 0.2,
    mortalityRate: 0.03,
    foodDepletionPerHour: 1.6,
    foodBlockadePenalty: 4.0,
    powerDepletionPerHour: 1.3,
    powerBlockadePenalty: 3.0,
    pirateSpawnIntervalHours: 6,
    pirateShipRange: [8, 28],
    pirateDistanceRange: [6, 24],
    pirateSpeedRange: [1, 4],
    randomSeed: 42
  },
  cities: [
    { name: "Tokyo", population: 37000, water: 1000, food: 1000, power: 1000, defense: 100 },
    { name: "Shanghai", population: 24000, water: 800, food: 900, power: 850, defense: 80 },
    { name: "Singapore", population: 5500, water: 600, food: 500, power: 700, defense: 120 },
    { name: "Mumbai", population: 20000, water: 700, food: 800, power: 600, defense: 70 },
    { name: "New York", population: 19000, water: 900, food: 850, power: 950, defense: 150 },
    { name: "Los Angeles", population: 13000, water: 700, food: 800, power: 900, defense: 120 },
    { name: "Rio", population: 12000, water: 800, food: 700, power: 650, defense: 90 },
    { name: "Sydney", population: 5000, water: 600, food: 650, power: 700, defense: 110 },
    { name: "London", population: 9000, water: 750, food: 800, power: 850, defense: 140 },
    { name: "Hamburg", population: 1800, water: 500, food: 550, power: 600, defense: 100 },
    { name: "Cape Town", population: 4000, water: 450, food: 500, power: 550, defense: 85 },
    { name: "Istanbul", population: 15000, water: 600, food: 700, power: 650, defense: 95 },
    { name: "Dubai", population: 3000, water: 400, food: 450, power: 800, defense: 110 },
    { name: "Hong Kong", population: 7000, water: 600, food: 600, power: 700, defense: 130 },
    { name: "Miami", population: 4500, water: 650, food: 600, power: 700, defense: 100 }
  ]
};