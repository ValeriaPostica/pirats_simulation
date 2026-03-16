"""Main simulation engine for Coastal Siege."""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path
import random

from coastal_siege.config import AppConfig, load_config
from coastal_siege.entities import CityState, PirateFleet
from coastal_siege.models import (
    blockade_effectiveness,
    lanchester_losses,
    population_growth,
    resource_depletion,
)
from coastal_siege.visualization import SimulationVisualizer


class CoastalSiegeSimulation:
    """Run the configured real-time coastal resource and blockade simulation."""

    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self.random = random.Random(config.simulation.random_seed)
        self.current_hour = 0.0
        self.next_spawn_hour = config.simulation.pirate_spawn_interval_hours
        self.next_export_hour = 0.0
        self.pirate_counter = 0
        self.pirates: list[PirateFleet] = []
        self.event_log: list[str] = []
        self.cities = {
            city.name: CityState(
                name=city.name,
                population=city.population,
                water=city.water,
                food=city.food,
                power=city.power,
                defense=city.defense,
            )
            for city in config.cities
        }

        highlighted_cities = [city.name for city in sorted(config.cities, key=lambda item: item.population, reverse=True)[:5]]
        self.visualizer = SimulationVisualizer(highlighted_cities=highlighted_cities)
        self.history = {
            "hours": [],
            "total_population": [],
            "total_water": [],
            "total_food": [],
            "total_power": [],
            "blockaded_cities": [],
            "pirate_ships": [],
        }
        self.city_histories = {city_name: [] for city_name in highlighted_cities}
        self.export_file = self._initialize_export_file()
        self._log_event("Command initialized. Fleet sensors online.")

    def _initialize_export_file(self) -> Path:
        export_dir = Path(self.config.simulation.export_path)
        export_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        export_path = export_dir / f"coastal_siege_{timestamp}.csv"
        with export_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(
                handle,
                fieldnames=[
                    "simulation_hour",
                    "city",
                    "population",
                    "water",
                    "food",
                    "power",
                    "defense",
                    "military_strength",
                    "blockaded",
                    "blockade_effectiveness",
                    "pirate_ships_arrived",
                    "pirate_ships_en_route",
                ],
            )
            writer.writeheader()
        return export_path

    def update_pirate_positions(self, dt: float) -> None:
        """Advance every pirate fleet toward its target city."""
        for pirate in self.pirates:
            pirate.distance_remaining = max(0.0, pirate.distance_remaining - pirate.speed * dt)

    def _log_event(self, message: str) -> None:
        """Append a timestamped event to the command log."""
        self.event_log.append(f"H+{self.current_hour:05.1f}  {message}")
        self.event_log = self.event_log[-8:]

    def update_blockade_status(self) -> None:
        """Set blockade state for each city from arrived pirate fleets."""
        arrived_by_city = {city_name: 0.0 for city_name in self.cities}
        for pirate in self.pirates:
            if pirate.arrived and pirate.ships > 0.0:
                arrived_by_city[pirate.target_city] += pirate.ships

        for city_name, city in self.cities.items():
            previous_blockade = city.blockaded
            arrived_ships = arrived_by_city[city_name]
            city.blockaded = arrived_ships > 0.0
            city.blockade_effectiveness = blockade_effectiveness(arrived_ships, city.defense)
            if city.blockaded and not previous_blockade:
                self._log_event(
                    f"{city_name} under blockade. Threat level {city.blockade_effectiveness:.0%}."
                )
            elif previous_blockade and not city.blockaded:
                self._log_event(f"{city_name} cleared its blockade perimeter.")

    def deplete_resources(self, dt: float) -> None:
        """Apply hourly resource depletion to each city."""
        params = self.config.simulation
        for city in self.cities.values():
            city.elapsed_hours += dt
            blockaded = city.blockaded
            blockade_scale = city.blockade_effectiveness
            city.water = resource_depletion(city.water, dt, blockaded)
            city.food = max(
                0.0,
                city.food
                - params.food_depletion_per_hour * dt
                - params.food_blockade_penalty * blockade_scale,
            )
            city.power = max(
                0.0,
                city.power
                - params.power_depletion_per_hour * dt
                - params.power_blockade_penalty * blockade_scale,
            )

    def resolve_naval_combat(self, dt: float) -> None:
        """Resolve combat between city defenders and arrived pirate fleets."""
        remaining_pirates: list[PirateFleet] = []
        for pirate in self.pirates:
            if not pirate.arrived or pirate.ships <= 0.0:
                remaining_pirates.append(pirate)
                continue

            city = self.cities[pirate.target_city]
            military_delta, pirate_delta = lanchester_losses(city.military_strength, pirate.ships, dt)
            city.military_strength = max(0.0, city.military_strength + military_delta)
            pirate.ships = max(0.0, pirate.ships + pirate_delta)
            if city.military_strength == 0.0:
                self._log_event(f"{city.name} harbor defense neutralized.")
            if pirate.ships > 0.0:
                remaining_pirates.append(pirate)
            else:
                self._log_event(f"Pirate fleet {pirate.identifier} destroyed off {city.name}.")

        self.pirates = remaining_pirates

    def update_populations(self, dt: float) -> None:
        """Advance city populations based on resources and mortality pressure."""
        mortality = self.config.simulation.mortality_rate
        for city in self.cities.values():
            delta = population_growth(
                population=city.population,
                initial_population=city.initial_population,
                resources=city.current_resources,
                initial_resources=city.initial_resources,
                mortality=mortality,
                dt=dt,
            )
            previous_population = city.population
            city.population = max(0.0, city.population + delta)
            crisis_threshold = max(1.0, 0.4 * city.initial_population)
            if previous_population >= crisis_threshold and city.population < crisis_threshold:
                self._log_event(f"{city.name} is in humanitarian crisis.")

    def spawn_new_pirates(self) -> None:
        """Spawn new pirate fleets when the next spawn threshold is reached."""
        params = self.config.simulation
        while self.current_hour >= self.next_spawn_hour:
            self.pirate_counter += 1
            target_city = self.random.choices(
                population=list(self.cities.keys()),
                weights=[city.population for city in self.cities.values()],
                k=1,
            )[0]
            ship_count = self.random.randint(*params.pirate_ship_range)
            distance = self.random.uniform(*params.pirate_distance_range)
            speed = self.random.uniform(*params.pirate_speed_range)
            self.pirates.append(
                PirateFleet(
                    identifier=self.pirate_counter,
                    target_city=target_city,
                    ships=float(ship_count),
                    distance_remaining=distance,
                    initial_distance=distance,
                    speed=speed,
                )
            )
            self._log_event(
                f"Pirate fleet {self.pirate_counter} spotted heading for {target_city} with {ship_count} ships."
            )
            self.next_spawn_hour += params.pirate_spawn_interval_hours

    def record_history(self) -> None:
        """Record aggregate and major-city history for plotting."""
        self.history["hours"].append(self.current_hour)
        self.history["total_population"].append(sum(city.population for city in self.cities.values()))
        self.history["total_water"].append(sum(city.water for city in self.cities.values()))
        self.history["total_food"].append(sum(city.food for city in self.cities.values()))
        self.history["total_power"].append(sum(city.power for city in self.cities.values()))
        self.history["blockaded_cities"].append(sum(1 for city in self.cities.values() if city.blockaded))
        self.history["pirate_ships"].append(sum(pirate.ships for pirate in self.pirates))
        for city_name in self.city_histories:
            self.city_histories[city_name].append(self.cities[city_name].population)

    def export_hourly_data(self) -> None:
        """Append city state snapshots to the CSV export once per simulated hour."""
        if self.current_hour + 1e-9 < self.next_export_hour:
            return

        with self.export_file.open("a", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(
                handle,
                fieldnames=[
                    "simulation_hour",
                    "city",
                    "population",
                    "water",
                    "food",
                    "power",
                    "defense",
                    "military_strength",
                    "blockaded",
                    "blockade_effectiveness",
                    "pirate_ships_arrived",
                    "pirate_ships_en_route",
                ],
            )
            for city in self.cities.values():
                arrived = sum(
                    pirate.ships
                    for pirate in self.pirates
                    if pirate.target_city == city.name and pirate.arrived and pirate.ships > 0.0
                )
                en_route = sum(
                    pirate.ships
                    for pirate in self.pirates
                    if pirate.target_city == city.name and not pirate.arrived and pirate.ships > 0.0
                )
                writer.writerow(
                    {
                        "simulation_hour": round(self.current_hour, 3),
                        "city": city.name,
                        "population": round(city.population, 3),
                        "water": round(city.water, 3),
                        "food": round(city.food, 3),
                        "power": round(city.power, 3),
                        "defense": city.defense,
                        "military_strength": round(city.military_strength, 3),
                        "blockaded": city.blockaded,
                        "blockade_effectiveness": round(city.blockade_effectiveness, 4),
                        "pirate_ships_arrived": round(arrived, 3),
                        "pirate_ships_en_route": round(en_route, 3),
                    }
                )
        self.next_export_hour += 1.0

    def step(self) -> None:
        """Run one simulation step in the required order."""
        dt = self.config.simulation.time_step_hours
        self.update_pirate_positions(dt)
        self.update_blockade_status()
        self.deplete_resources(dt)
        self.resolve_naval_combat(dt)
        self.update_populations(dt)
        self.current_hour += dt
        self.spawn_new_pirates()
        self.record_history()
        self.visualizer.update(
            history=self.history,
            cities=self.cities,
            pirates=self.pirates,
            recent_events=self.event_log,
            current_hour=self.current_hour,
        )
        self.export_hourly_data()

    def run(self) -> None:
        """Run the real-time simulation loop until the configured duration or window close."""
        self.record_history()
        self.visualizer.update(
            history=self.history,
            cities=self.cities,
            pirates=self.pirates,
            recent_events=self.event_log,
            current_hour=self.current_hour,
        )
        self.export_hourly_data()

        total_hours = self.config.simulation.total_hours
        delay = self.config.simulation.real_time_delay_seconds
        while self.current_hour < total_hours and not self.visualizer.closed:
            if self.visualizer.paused:
                self.visualizer.wait(delay)
                continue
            self.step()
            self.visualizer.wait(delay)


def build_simulation(config_path: str | Path) -> CoastalSiegeSimulation:
    """Construct a simulation instance from a JSON config path."""
    return CoastalSiegeSimulation(load_config(config_path))