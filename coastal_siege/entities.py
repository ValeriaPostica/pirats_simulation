"""State containers for the Coastal Siege simulation."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class CityState:
    """Mutable simulation state for one city."""

    name: str
    population: float
    water: float
    food: float
    power: float
    defense: float
    military_strength: float = field(init=False)
    blockaded: bool = False
    blockade_effectiveness: float = 0.0
    exports: tuple[str, ...] = ()
    imports: tuple[str, ...] = ()
    flag: str = ""

    initial_population: float = field(init=False)
    initial_water: float = field(init=False)
    initial_food: float = field(init=False)
    initial_power: float = field(init=False)
    elapsed_hours: float = 0.0

    def __post_init__(self) -> None:
        self.initial_population = self.population
        self.initial_water = self.water
        self.initial_food = self.food
        self.initial_power = self.power
        self.military_strength = self.defense

    @property
    def current_resources(self) -> float:
        """Return the current aggregate resource stockpile."""
        return self.water + self.food + self.power

    @property
    def initial_resources(self) -> float:
        """Return the baseline aggregate resource stockpile."""
        return self.initial_water + self.initial_food + self.initial_power


@dataclass(slots=True)
class PirateFleet:
    """A pirate flotilla hunting a target merchant convoy.

    Pirates never sail to or attack cities directly in this model.
    """

    identifier: int
    target_city: str
    target_ship_id: int
    ships: float
    distance_remaining: float
    initial_distance: float
    speed: float

    @property
    def arrived(self) -> bool:
        """Return whether the pirate fleet has reached its target blockade zone."""
        return self.distance_remaining <= 0.0


@dataclass(slots=True)
class MerchantShip:
    """A merchant ship carrying a resource between two cities."""

    identifier: int
    origin_city: str
    destination_city: str
    resource: str
    cargo: float
    distance_remaining: float
    initial_distance: float
    speed: float
    flag: str = ""
    escort_strength: float = 0.0
    loading_hours_remaining: float = 0.0
    unloading_hours_remaining: float = 0.0

    @property
    def arrived(self) -> bool:
        return self.distance_remaining <= 0.0