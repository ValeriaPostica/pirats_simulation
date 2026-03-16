"""Mathematical models used by the Coastal Siege simulation."""

from __future__ import annotations

import math


def resource_depletion(initial_water: float, elapsed_hours: float, blockaded: bool) -> float:
    """Return the remaining water after linear depletion and blockade pressure."""
    blockade_term = 3.0 if blockaded else 0.0
    remaining = initial_water - 2.0 * elapsed_hours - blockade_term
    return max(0.0, remaining)


def lanchester_losses(military: float, pirates: float, dt: float) -> tuple[float, float]:
    """Return military and pirate force deltas for a Lanchester-style naval exchange."""
    military_loss = -0.1 * pirates * dt
    pirate_loss = -0.1 * military * dt
    return military_loss, pirate_loss


def population_growth(
    population: float,
    initial_population: float,
    resources: float,
    initial_resources: float,
    mortality: float,
    dt: float,
) -> float:
    """Return the population delta over ``dt`` using logistic growth and scarcity mortality."""
    if initial_population <= 0 or initial_resources <= 0:
        return 0.0

    resource_ratio = max(0.0, min(1.0, resources / initial_resources))
    growth_rate = 0.02 * population * (1.0 - population / initial_population)
    scarcity_rate = mortality * (1.0 - resource_ratio) * population
    return (growth_rate - scarcity_rate) * dt


def blockade_effectiveness(ships: float, defense: float) -> float:
    """Return blockade effectiveness in the range [0, 1)."""
    safe_defense = max(defense, 1e-6)
    effectiveness = 1.0 - math.exp(-0.2 * ships / safe_defense)
    return max(0.0, min(1.0, effectiveness))