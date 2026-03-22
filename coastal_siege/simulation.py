"""Main simulation engine for Coastal Siege."""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path
import random

from coastal_siege.config import AppConfig, load_config
from coastal_siege.entities import CityState, MerchantShip, PirateFleet
from coastal_siege.models import (
    blockade_effectiveness,
    lanchester_losses,
    population_growth,
    resource_depletion,
)
from coastal_siege.visualization import SimulationVisualizer


RESOURCE_COLORS: dict[str, str] = {
    "water": "#4aa3a2",
    "food": "#8fb339",
    "power": "#f4a259",
}


DEFAULT_CITY_FLAGS: dict[str, str] = {
    "Tokyo": "JP",
    "Shanghai": "CN",
    "Singapore": "SG",
    "Mumbai": "IN",
    "New York": "US",
    "Los Angeles": "US",
    "Rio": "BR",
    "Sydney": "AU",
    "London": "GB",
    "Hamburg": "DE",
    "Cape Town": "ZA",
    "Istanbul": "TR",
    "Dubai": "AE",
    "Hong Kong": "HK",
    "Miami": "US",
}


class CoastalSiegeSimulation:
    """Run the configured real-time coastal resource and blockade simulation."""

    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self.random = random.Random(config.simulation.random_seed)
        self.current_hour = 0.0
        self.next_spawn_hour = config.simulation.pirate_spawn_interval_hours
        self.next_trade_hour = config.simulation.trade_spawn_interval_hours
        self.next_export_hour = 0.0
        self.pirate_counter = 0
        self.merchant_counter = 0
        self.next_trade_origin_index = 0
        self.pirates: list[PirateFleet] = []
        self.merchant_ships: list[MerchantShip] = []
        self.merchant_ships_sunk = 0
        self.merchant_deliveries_since_last_export: dict[str, int] = {}
        self.event_log: list[str] = []
        self.cities = {
            city.name: CityState(
                name=city.name,
                population=city.population,
                water=city.water,
                food=city.food,
                power=city.power,
                defense=city.defense,
                exports=city.exports,
                imports=city.imports,
                flag=city.flag or DEFAULT_CITY_FLAGS.get(city.name, city.name[:2].upper()),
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
            "merchant_ships": [],
            "merchant_ships_sunk": [],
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
                    "merchant_ships_arrived",
                    "merchant_ships_en_route",
                    "merchant_ships_sunk_total",
                ],
            )
            writer.writeheader()
        return export_path

    def update_pirate_positions(self, dt: float) -> None:
        """Advance every pirate fleet toward its target convoy."""
        candidates = [
            ship
            for ship in self.merchant_ships
            if ship.loading_hours_remaining <= 0.0 and not ship.arrived and ship.cargo > 0.0
        ]
        ships_by_id = {ship.identifier: ship for ship in candidates}

        remaining: list[PirateFleet] = []
        for pirate in self.pirates:
            if pirate.ships <= 0.0:
                continue

            if pirate.target_ship_id not in ships_by_id:
                if not candidates:
                    continue
                new_target = self.random.choice(candidates)
                pirate.target_ship_id = new_target.identifier
                pirate.target_city = new_target.destination_city
                pirate.distance_remaining = max(2.0, min(pirate.distance_remaining, self.random.uniform(2.0, 10.0)))
                self._log_event(
                    f"Pirate fleet {pirate.identifier} retargeted to convoy {new_target.identifier} ({new_target.origin_city} → {new_target.destination_city})."
                )

            pirate.distance_remaining = max(0.0, pirate.distance_remaining - pirate.speed * dt)
            remaining.append(pirate)

        self.pirates = remaining

    def produce_resources(self, dt: float) -> None:
        """Regenerate a small amount of exported resources each tick.

        This prevents trade from collapsing permanently once stockpiles run low.
        """
        params = self.config.simulation
        production_per_10k = max(0.0, params.production_per_10k_pop_per_hour)
        cap_multiplier = max(1.0, params.production_cap_multiplier)

        for city in self.cities.values():
            if not city.exports:
                continue
            hourly = (production_per_10k * max(0.0, city.population) / 10_000.0) * dt
            per_resource = hourly / max(1, len(city.exports))
            for resource in city.exports:
                current = self._get_city_resource(city, resource)
                # Use initial stockpile as the "contract" baseline for caps.
                if resource == "water":
                    baseline = city.initial_water
                elif resource == "food":
                    baseline = city.initial_food
                elif resource == "power":
                    baseline = city.initial_power
                else:
                    baseline = 0.0
                cap = max(baseline, 1.0) * cap_multiplier
                self._set_city_resource(city, resource, min(cap, current + per_resource))

    def update_merchant_positions(self, dt: float) -> None:
        """Advance each merchant ship along its route.

        Merchant ships go through phases:
        - loading at origin
        - sailing
        - unloading at destination
        """
        unload_hours = max(0.0, self.config.simulation.trade_unloading_hours)
        for ship in self.merchant_ships:
            if ship.loading_hours_remaining > 0.0:
                ship.loading_hours_remaining = max(0.0, ship.loading_hours_remaining - dt)
                continue

            if ship.distance_remaining > 0.0:
                ship.distance_remaining = max(0.0, ship.distance_remaining - ship.speed * dt)
                if ship.distance_remaining == 0.0 and ship.unloading_hours_remaining <= 0.0:
                    ship.unloading_hours_remaining = unload_hours
                continue

            if ship.unloading_hours_remaining > 0.0:
                ship.unloading_hours_remaining = max(0.0, ship.unloading_hours_remaining - dt)

    def _log_event(self, message: str) -> None:
        """Append a timestamped event to the command log."""
        self.event_log.append(f"H+{self.current_hour:05.1f}  {message}")
        self.event_log = self.event_log[-8:]

    def update_blockade_status(self) -> None:
        """Keep city-level blockade indicators disabled.

        Pirate fleets only attack merchant ships; they never blockade or attack cities directly.
        """
        for city in self.cities.values():
            city.blockaded = False
            city.blockade_effectiveness = 0.0

    def _resource_attr(self, resource: str) -> str:
        if resource not in {"water", "food", "power"}:
            raise ValueError(f"Unknown resource '{resource}'.")
        return resource

    def _get_city_resource(self, city: CityState, resource: str) -> float:
        return float(getattr(city, self._resource_attr(resource)))

    def _set_city_resource(self, city: CityState, resource: str, value: float) -> None:
        setattr(city, self._resource_attr(resource), max(0.0, float(value)))

    def _choose_trade_destination(self, origin: CityState, resource: str) -> CityState:
        candidates = [
            city
            for city in self.cities.values()
            if city.name != origin.name and resource in city.imports
        ]
        if not candidates:
            candidates = [city for city in self.cities.values() if city.name != origin.name]

        # Trade contracts: prefer cities that are currently short on the imported resource.
        weights: list[float] = []
        for city in candidates:
            current = self._get_city_resource(city, resource)
            if resource == "water":
                baseline = city.initial_water
            elif resource == "food":
                baseline = city.initial_food
            else:
                baseline = city.initial_power
            shortage = 0.0 if baseline <= 0.0 else max(0.0, min(1.0, (baseline - current) / baseline))
            weights.append(0.2 + 1.8 * shortage)

        return self.random.choices(candidates, weights=weights, k=1)[0]

    def spawn_trade_ships(self) -> None:
        """Spawn merchant ships based on city export definitions."""
        params = self.config.simulation
        while self.current_hour >= self.next_trade_hour:
            ships_to_spawn = self.random.randint(*params.trade_ship_range)
            exporters = list(self.cities.values())
            if not exporters:
                self.next_trade_hour += params.trade_spawn_interval_hours
                continue

            spawned = 0
            attempts = 0
            max_attempts = len(exporters) * 2
            while spawned < ships_to_spawn and attempts < max_attempts:
                origin = exporters[self.next_trade_origin_index % len(exporters)]
                self.next_trade_origin_index = (self.next_trade_origin_index + 1) % len(exporters)
                attempts += 1

                if not origin.exports:
                    continue

                resource = next(iter(origin.exports))
                destination = self._choose_trade_destination(origin, resource)
                requested_cargo = self.random.uniform(*params.trade_cargo_range)
                available = self._get_city_resource(origin, resource)
                cargo = min(requested_cargo, available)
                if cargo <= 0.0:
                    continue

                self._set_city_resource(origin, resource, available - cargo)

                self.merchant_counter += 1
                distance = self.random.uniform(*params.trade_distance_range)
                speed = self.random.uniform(*params.trade_speed_range)
                escort_strength = max(
                    0.0,
                    min(
                        0.75,
                        params.convoy_escort_base + params.convoy_escort_per_defense * destination.defense,
                    ),
                )
                self.merchant_ships.append(
                    MerchantShip(
                        identifier=self.merchant_counter,
                        origin_city=origin.name,
                        destination_city=destination.name,
                        resource=resource,
                        cargo=cargo,
                        distance_remaining=distance,
                        initial_distance=distance,
                        speed=speed,
                        flag=origin.flag,
                        escort_strength=escort_strength,
                        loading_hours_remaining=max(0.0, params.trade_loading_hours),
                        unloading_hours_remaining=0.0,
                    )
                )
                spawned += 1
                self._log_event(
                    f"Convoy {self.merchant_counter} departed {origin.name} → {destination.name} carrying {resource}."
                )

            self.next_trade_hour += params.trade_spawn_interval_hours

    def deliver_trade_ships(self) -> None:
        """Deliver cargo for arrived merchant ships and remove them from the active list."""
        remaining: list[MerchantShip] = []
        for ship in self.merchant_ships:
            if ship.loading_hours_remaining > 0.0:
                remaining.append(ship)
                continue

            if not ship.arrived or ship.unloading_hours_remaining > 0.0:
                remaining.append(ship)
                continue

            destination = self.cities[ship.destination_city]
            current = self._get_city_resource(destination, ship.resource)
            self._set_city_resource(destination, ship.resource, current + ship.cargo)
            self.merchant_deliveries_since_last_export[ship.destination_city] = (
                self.merchant_deliveries_since_last_export.get(ship.destination_city, 0) + 1
            )
            self._log_event(
                f"Convoy {ship.identifier} delivered {ship.resource} to {ship.destination_city}."
            )
        self.merchant_ships = remaining

    def resolve_pirate_raids_on_shipping(self, dt: float) -> None:
        """Let intercepting pirate fleets raid their target merchant ships."""
        if not self.merchant_ships:
            return

        _ = dt
        ships_by_id = {ship.identifier: ship for ship in self.merchant_ships}
        remaining_pirates: list[PirateFleet] = []

        for pirate in self.pirates:
            if pirate.ships <= 0.0:
                continue
            if not pirate.arrived:
                remaining_pirates.append(pirate)
                continue

            ship = ships_by_id.get(pirate.target_ship_id)
            if not ship:
                continue
            if ship.loading_hours_remaining > 0.0 or ship.arrived or ship.cargo <= 0.0:
                continue

            escort = max(0.0, min(0.75, ship.escort_strength))
            base_success = max(0.08, min(0.97, 0.55 + 0.01 * pirate.ships - 0.9 * escort))
            if self.random.random() < base_success:
                ship.cargo = 0.0
                ship.distance_remaining = 0.0
                ship.initial_distance = max(ship.initial_distance, 1.0)
                ship.unloading_hours_remaining = 0.0
                self.merchant_ships_sunk += 1
                self._log_event(
                    f"Pirates intercepted convoy {ship.identifier} at sea (lost {ship.resource})."
                )
            else:
                pirate.ships = max(0.0, pirate.ships - (2.0 + 3.0 * escort))
                self._log_event(f"Convoy {ship.identifier} fought off a pirate raid (escorts held).")

        self.pirates = remaining_pirates
        self.merchant_ships = [
            ship for ship in self.merchant_ships if not (ship.cargo <= 0.0 and ship.arrived)
        ]

    def deplete_resources(self, dt: float) -> None:
        """Apply hourly resource depletion to each city.

        Pirate fleets do not directly deplete city resources; their impact is via raiding convoys.
        """
        params = self.config.simulation
        for city in self.cities.values():
            city.elapsed_hours += dt
            city.water = resource_depletion(city.water, dt, False)
            city.food = max(
                0.0,
                city.food
                - params.food_depletion_per_hour * dt,
            )
            city.power = max(
                0.0,
                city.power
                - params.power_depletion_per_hour * dt,
            )

    def resolve_naval_combat(self, dt: float) -> None:
        """No-op.

        Pirates never fight cities directly; their only interaction is convoy raiding.
        """
        _ = dt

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
            candidates = [
                ship
                for ship in self.merchant_ships
                if ship.loading_hours_remaining <= 0.0 and not ship.arrived and ship.cargo > 0.0
            ]
            if not candidates:
                self.next_spawn_hour += params.pirate_spawn_interval_hours
                continue

            self.pirate_counter += 1
            target_ship = self.random.choice(candidates)
            target_city = target_ship.destination_city
            ship_count = self.random.randint(*params.pirate_ship_range)
            distance = self.random.uniform(*params.pirate_distance_range)
            speed = self.random.uniform(*params.pirate_speed_range)
            self.pirates.append(
                PirateFleet(
                    identifier=self.pirate_counter,
                    target_ship_id=target_ship.identifier,
                    target_city=target_city,
                    ships=float(ship_count),
                    distance_remaining=distance,
                    initial_distance=distance,
                    speed=speed,
                )
            )
            self._log_event(
                f"Pirate fleet {self.pirate_counter} hunting convoy {target_ship.identifier} ({target_ship.origin_city} → {target_ship.destination_city}) with {ship_count} ships."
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
        self.history["merchant_ships"].append(float(len(self.merchant_ships)))
        self.history["merchant_ships_sunk"].append(float(self.merchant_ships_sunk))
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
                    "merchant_ships_arrived",
                    "merchant_ships_en_route",
                    "merchant_ships_sunk_total",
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
                merchant_en_route = sum(
                    1
                    for ship in self.merchant_ships
                    if ship.destination_city == city.name and not ship.arrived and ship.cargo > 0.0
                )
                merchant_delivered = self.merchant_deliveries_since_last_export.get(city.name, 0)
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
                        "merchant_ships_arrived": int(merchant_delivered),
                        "merchant_ships_en_route": int(merchant_en_route),
                        "merchant_ships_sunk_total": int(self.merchant_ships_sunk),
                    }
                )

        self.merchant_deliveries_since_last_export.clear()
        self.next_export_hour += 1.0

    def step(self) -> None:
        """Run one simulation step in the required order."""
        dt = self.config.simulation.time_step_hours
        self.update_pirate_positions(dt)
        self.update_merchant_positions(dt)
        self.update_blockade_status()
        self.resolve_pirate_raids_on_shipping(dt)
        self.deliver_trade_ships()
        self.produce_resources(dt)
        self.deplete_resources(dt)
        self.resolve_naval_combat(dt)
        self.update_populations(dt)
        self.current_hour += dt
        self.spawn_trade_ships()
        self.spawn_new_pirates()
        self.record_history()
        self.visualizer.update(
            history=self.history,
            cities=self.cities,
            pirates=self.pirates,
            merchant_ships=self.merchant_ships,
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
            merchant_ships=self.merchant_ships,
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