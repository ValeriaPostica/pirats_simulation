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
    exports: tuple[str, ...] = ()
    imports: tuple[str, ...] = ()
    flag: str = ""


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
    trade_spawn_interval_hours: float
    trade_ship_range: tuple[int, int]
    trade_cargo_range: tuple[float, float]
    trade_speed_range: tuple[float, float]
    trade_distance_range: tuple[float, float]
    trade_loading_hours: float
    trade_unloading_hours: float
    production_per_10k_pop_per_hour: float
    production_cap_multiplier: float
    convoy_escort_base: float
    convoy_escort_per_defense: float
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
        trade_spawn_interval_hours=float(simulation_raw.get("trade_spawn_interval_hours", 2.0)),
        trade_ship_range=(
            int(simulation_raw.get("trade_ship_range", [2, 5])[0]),
            int(simulation_raw.get("trade_ship_range", [2, 5])[1]),
        ),
        trade_cargo_range=(
            float(simulation_raw.get("trade_cargo_range", [30.0, 90.0])[0]),
            float(simulation_raw.get("trade_cargo_range", [30.0, 90.0])[1]),
        ),
        trade_speed_range=(
            float(simulation_raw.get("trade_speed_range", [1.2, 3.2])[0]),
            float(simulation_raw.get("trade_speed_range", [1.2, 3.2])[1]),
        ),
        trade_distance_range=(
            float(simulation_raw.get("trade_distance_range", [18.0, 64.0])[0]),
            float(simulation_raw.get("trade_distance_range", [18.0, 64.0])[1]),
        ),
        trade_loading_hours=float(simulation_raw.get("trade_loading_hours", 1.5)),
        trade_unloading_hours=float(simulation_raw.get("trade_unloading_hours", 1.0)),
        production_per_10k_pop_per_hour=float(simulation_raw.get("production_per_10k_pop_per_hour", 2.2)),
        production_cap_multiplier=float(simulation_raw.get("production_cap_multiplier", 1.5)),
        convoy_escort_base=float(simulation_raw.get("convoy_escort_base", 0.12)),
        convoy_escort_per_defense=float(simulation_raw.get("convoy_escort_per_defense", 0.0018)),
        export_path=str(simulation_raw["export_path"]),
        random_seed=int(simulation_raw["random_seed"]),
    )

    def _default_exports_imports(city_payload: dict[str, object]) -> tuple[tuple[str, ...], tuple[str, ...]]:
        resources = {
            "water": float(city_payload.get("water", 0.0) or 0.0),
            "food": float(city_payload.get("food", 0.0) or 0.0),
            "power": float(city_payload.get("power", 0.0) or 0.0),
        }
        export_resource = max(resources, key=resources.get)
        exports = (export_resource,)
        imports = tuple(resource for resource in ("water", "food", "power") if resource != export_resource)
        return exports, imports

    cities: list[CityConfig] = []
    for city in payload["cities"]:
        exports_raw = city.get("exports")
        imports_raw = city.get("imports")
        exports, imports = _default_exports_imports(city)
        if exports_raw:
            export_candidate = str(list(exports_raw)[0])
            if export_candidate in {"water", "food", "power"}:
                exports = (export_candidate,)
                imports = tuple(resource for resource in ("water", "food", "power") if resource != export_candidate)

        if imports_raw:
            provided_imports = [str(item) for item in imports_raw]
            filtered_imports = tuple(
                resource
                for resource in provided_imports
                if resource in {"water", "food", "power"} and resource not in exports
            )
            if filtered_imports:
                imports = filtered_imports

        cities.append(
            CityConfig(
                name=city["name"],
                population=float(city["population"]),
                water=float(city["water"]),
                food=float(city["food"]),
                power=float(city["power"]),
                defense=float(city["defense"]),
                exports=exports,
                imports=imports,
                flag=str(city.get("flag", "")),
            )
        )

    cities = tuple(cities)
    return AppConfig(simulation=simulation, cities=cities)