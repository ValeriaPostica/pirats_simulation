"""Entry point for the Coastal Siege simulation."""

from __future__ import annotations

import argparse

from coastal_siege.simulation import build_simulation


def parse_args() -> argparse.Namespace:
    """Parse command line arguments for the simulation runner."""
    parser = argparse.ArgumentParser(description="Run the Coastal Siege real-time simulation.")
    parser.add_argument(
        "--config",
        default="config.json",
        help="Path to the JSON configuration file.",
    )
    return parser.parse_args()


def main() -> None:
    """Start the Coastal Siege simulation."""
    args = parse_args()
    simulation = build_simulation(args.config)
    simulation.run()


if __name__ == "__main__":
    main()