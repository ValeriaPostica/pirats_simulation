"""Unit tests for Coastal Siege mathematical models."""

from __future__ import annotations

import math
import unittest

from coastal_siege.models import (
    blockade_effectiveness,
    lanchester_losses,
    population_growth,
    resource_depletion,
)


class ResourceDepletionTests(unittest.TestCase):
    def test_resource_depletion_without_blockade(self) -> None:
        self.assertEqual(resource_depletion(100.0, 5.0, False), 90.0)

    def test_resource_depletion_with_blockade(self) -> None:
        self.assertEqual(resource_depletion(100.0, 5.0, True), 87.0)


class LanchesterTests(unittest.TestCase):
    def test_lanchester_losses(self) -> None:
        military_loss, pirate_loss = lanchester_losses(120.0, 40.0, 2.0)
        self.assertEqual(military_loss, -8.0)
        self.assertEqual(pirate_loss, -24.0)


class PopulationGrowthTests(unittest.TestCase):
    def test_population_declines_under_scarcity(self) -> None:
        delta = population_growth(
            population=1000.0,
            initial_population=2000.0,
            resources=300.0,
            initial_resources=900.0,
            mortality=0.08,
            dt=1.0,
        )
        self.assertLess(delta, 0.0)

    def test_population_growth_can_be_positive(self) -> None:
        delta = population_growth(
            population=500.0,
            initial_population=2000.0,
            resources=850.0,
            initial_resources=900.0,
            mortality=0.01,
            dt=1.0,
        )
        self.assertGreater(delta, 0.0)


class BlockadeEffectivenessTests(unittest.TestCase):
    def test_blockade_effectiveness_matches_formula(self) -> None:
        expected = 1.0 - math.exp(-0.2 * 40.0 / 100.0)
        self.assertAlmostEqual(blockade_effectiveness(40.0, 100.0), expected)

    def test_blockade_effectiveness_is_clamped(self) -> None:
        value = blockade_effectiveness(1000.0, 0.0)
        self.assertGreaterEqual(value, 0.0)
        self.assertLessEqual(value, 1.0)


if __name__ == "__main__":
    unittest.main()