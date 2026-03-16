"""Configuration loading for Coastal Siege."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path


@dataclass(frozen=True, slots=True)
class CityConfig:
    """Immutable city parameters loaded from the config file."""

    name: str
    population: float
    water: float
    food: float
    power: float
    defense: float


@dataclass(frozen=True, slots=True)
class SimulationParameters:
    """Global simulation settings loaded from the config file."""

    time_step_hours: float
    total_hours: int
    real_time_delay_seconds: float
    mortality_rate: float
    food_depletion_per_hour: float
    food_blockade_penalty: float
    power_depletion_per_hour: float
    power_blockade_penalty: float
    pirate_spawn_interval_hours: float
    pirate_ship_range: tuple[int, int]
    pirate_distance_range: tuple[float, float]
    pirate_speed_range: tuple[float, float]
    export_path: str
    random_seed: int


@dataclass(frozen=True, slots=True)
class AppConfig:
    """Top-level application config."""

    simulation: SimulationParameters
    cities: tuple[CityConfig, ...]


def load_config(path: str | Path) -> AppConfig:
    """Load and validate the application config from JSON."""
    config_path = Path(path)
    payload = json.loads(config_path.read_text(encoding="utf-8"))

    simulation_raw = payload["simulation"]
    simulation = SimulationParameters(
        time_step_hours=float(simulation_raw["time_step_hours"]),
        total_hours=int(simulation_raw["total_hours"]),
        real_time_delay_seconds=float(simulation_raw["real_time_delay_seconds"]),
        mortality_rate=float(simulation_raw["mortality_rate"]),
        food_depletion_per_hour=float(simulation_raw["food_depletion_per_hour"]),
        food_blockade_penalty=float(simulation_raw["food_blockade_penalty"]),
        power_depletion_per_hour=float(simulation_raw["power_depletion_per_hour"]),
        power_blockade_penalty=float(simulation_raw["power_blockade_penalty"]),
        pirate_spawn_interval_hours=float(simulation_raw["pirate_spawn_interval_hours"]),
        pirate_ship_range=(
            int(simulation_raw["pirate_ship_range"][0]),
            int(simulation_raw["pirate_ship_range"][1]),
        ),
        pirate_distance_range=(
            float(simulation_raw["pirate_distance_range"][0]),
            float(simulation_raw["pirate_distance_range"][1]),
        ),
        pirate_speed_range=(
            float(simulation_raw["pirate_speed_range"][0]),
            float(simulation_raw["pirate_speed_range"][1]),
        ),
        export_path=str(simulation_raw["export_path"]),
        random_seed=int(simulation_raw["random_seed"]),
    )

    cities = tuple(
        CityConfig(
            name=city["name"],
            population=float(city["population"]),
            water=float(city["water"]),
            food=float(city["food"]),
            power=float(city["power"]),
            defense=float(city["defense"]),
        )
        for city in payload["cities"]
    )
    return AppConfig(simulation=simulation, cities=cities)