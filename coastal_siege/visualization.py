"""Matplotlib visualization support for the Coastal Siege simulation."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from math import cos, pi, sin

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch

from coastal_siege.entities import CityState, MerchantShip, PirateFleet


CITY_LAYOUT: dict[str, tuple[float, float]] = {
    "Tokyo": (0.84, 0.76),
    "Shanghai": (0.78, 0.68),
    "Singapore": (0.73, 0.50),
    "Mumbai": (0.62, 0.53),
    "New York": (0.18, 0.66),
    "Los Angeles": (0.08, 0.58),
    "Rio": (0.28, 0.24),
    "Sydney": (0.86, 0.16),
    "London": (0.44, 0.76),
    "Hamburg": (0.47, 0.80),
    "Cape Town": (0.54, 0.10),
    "Istanbul": (0.57, 0.66),
    "Dubai": (0.62, 0.58),
    "Hong Kong": (0.80, 0.62),
    "Miami": (0.20, 0.50),
}


RESOURCE_COLORS: dict[str, str] = {
    "water": "#4aa3a2",
    "food": "#8fb339",
    "power": "#f4a259",
}


class SimulationVisualizer:
    """Render real-time charts and handle pause or quit input."""

    def __init__(self, highlighted_cities: Sequence[str]) -> None:
        self.highlighted_cities = list(highlighted_cities)
        self.paused = False
        self.closed = False

        plt.ion()
        self.figure, self.axes = plt.subplots(2, 2, figsize=(14, 8))
        self.figure.patch.set_facecolor("#f4efe1")
        self.figure.canvas.mpl_connect("key_press_event", self._on_key_press)
        self.figure.canvas.mpl_connect("close_event", self._on_close)
        self.figure.suptitle("Coastal Siege", fontsize=22, fontweight="bold", color="#12343b")
        self.status_text = self.figure.text(0.015, 0.02, "", fontsize=10, color="#12343b")

    def _on_key_press(self, event: object) -> None:
        key = getattr(event, "key", None)
        if key in {" ", "p"}:
            self.paused = not self.paused
        elif key == "q":
            self.closed = True

    def _on_close(self, _event: object) -> None:
        self.closed = True

    def _style_axis(self, axis: plt.Axes, facecolor: str) -> None:
        axis.set_facecolor(facecolor)
        for spine in axis.spines.values():
            spine.set_color("#29545f")
            spine.set_linewidth(1.2)
        axis.tick_params(colors="#12343b", labelsize=9)
        axis.title.set_color("#12343b")
        axis.xaxis.label.set_color("#12343b")
        axis.yaxis.label.set_color("#12343b")

    def _city_health(self, city: CityState) -> float:
        population_ratio = city.population / max(city.initial_population, 1.0)
        resource_ratio = city.current_resources / max(city.initial_resources, 1.0)
        military_ratio = city.military_strength / max(city.defense, 1.0)
        score = 0.45 * population_ratio + 0.4 * resource_ratio + 0.15 * military_ratio
        return max(0.0, min(1.0, score))

    def _draw_tactical_map(
        self,
        axis: plt.Axes,
        cities: Mapping[str, CityState],
        pirates: Sequence[PirateFleet],
        merchant_ships: Sequence[MerchantShip],
    ) -> None:
        self._style_axis(axis, "#d7ebf0")
        axis.set_title("Tactical Sea Board", loc="left", fontsize=13, fontweight="bold")
        axis.set_xlim(0, 1)
        axis.set_ylim(0, 1)
        axis.set_xticks([])
        axis.set_yticks([])

        ocean_frame = FancyBboxPatch(
            (0.02, 0.04),
            0.96,
            0.90,
            boxstyle="round,pad=0.02,rounding_size=0.03",
            linewidth=1.5,
            edgecolor="#29545f",
            facecolor="#c4e1e7",
            alpha=0.95,
        )
        axis.add_patch(ocean_frame)

        for x_pos in (0.18, 0.42, 0.66, 0.86):
            axis.plot([x_pos, x_pos], [0.08, 0.92], linestyle="--", color="#7fb2be", linewidth=0.8, alpha=0.6)
        for y_pos in (0.22, 0.46, 0.70):
            axis.plot([0.04, 0.96], [y_pos, y_pos], linestyle="--", color="#7fb2be", linewidth=0.8, alpha=0.6)

        for city_name, city in cities.items():
            x_pos, y_pos = CITY_LAYOUT[city_name]
            health = self._city_health(city)
            city_color = "#2a9d8f" if health > 0.7 else "#e9c46a" if health > 0.45 else "#e76f51"
            if city.blockaded:
                city_color = "#c44536"
                axis.add_patch(Circle((x_pos, y_pos), 0.045 + 0.03 * city.blockade_effectiveness, color="#c44536", alpha=0.18))
            marker_size = 60 + 140 * city.population / max(city.initial_population, 1.0)
            axis.scatter(x_pos, y_pos, s=marker_size, color=city_color, edgecolors="#12343b", linewidths=1.2, zorder=3)
            axis.text(x_pos + 0.015, y_pos + 0.015, city_name, fontsize=8, color="#12343b", weight="bold")

        ships_by_id = {ship.identifier: ship for ship in merchant_ships}
        for pirate in pirates:
            ship = ships_by_id.get(pirate.target_ship_id)
            if not ship or ship.origin_city not in CITY_LAYOUT or ship.destination_city not in CITY_LAYOUT:
                continue

            origin_x, origin_y = CITY_LAYOUT[ship.origin_city]
            dest_x, dest_y = CITY_LAYOUT[ship.destination_city]
            ship_progress = 1.0 if ship.initial_distance <= 0.0 else 1.0 - ship.distance_remaining / ship.initial_distance
            ship_progress = max(0.0, min(1.0, ship_progress))
            target_x = origin_x + (dest_x - origin_x) * ship_progress
            target_y = origin_y + (dest_y - origin_y) * ship_progress

            if pirate.arrived or pirate.initial_distance <= 0.0:
                pirate_x, pirate_y = target_x + 0.02, target_y - 0.02
            else:
                angle = (pirate.identifier * 37 % 360) * pi / 180.0
                route_length = 0.10 + 0.16 * min(1.0, pirate.initial_distance / 24.0)
                origin_x = min(0.96, max(0.04, target_x + cos(angle) * route_length))
                origin_y = min(0.92, max(0.08, target_y + sin(angle) * route_length))
                progress = 1.0 - pirate.distance_remaining / pirate.initial_distance
                pirate_x = origin_x + (target_x - origin_x) * progress
                pirate_y = origin_y + (target_y - origin_y) * progress
                axis.plot([origin_x, target_x], [origin_y, target_y], color="#a8cfd7", linewidth=1.0, alpha=0.4, zorder=1)
            axis.scatter(
                pirate_x,
                pirate_y,
                s=30 + pirate.ships * 3.0,
                marker="^",
                color="#8d0801",
                edgecolors="#f4efe1",
                linewidths=0.7,
                zorder=4,
            )

        for ship in merchant_ships:
            if ship.origin_city not in CITY_LAYOUT or ship.destination_city not in CITY_LAYOUT:
                continue
            origin_x, origin_y = CITY_LAYOUT[ship.origin_city]
            dest_x, dest_y = CITY_LAYOUT[ship.destination_city]
            progress = 1.0 if ship.initial_distance <= 0.0 else 1.0 - ship.distance_remaining / ship.initial_distance
            progress = max(0.0, min(1.0, progress))
            ship_x = origin_x + (dest_x - origin_x) * progress
            ship_y = origin_y + (dest_y - origin_y) * progress
            color = RESOURCE_COLORS.get(ship.resource, "#264653")
            axis.scatter(
                ship_x,
                ship_y,
                s=42,
                marker="o",
                color=color,
                edgecolors="#12343b",
                linewidths=0.9,
                zorder=5,
            )
            if ship.flag:
                axis.text(
                    ship_x + 0.01,
                    ship_y - 0.012,
                    ship.flag,
                    fontsize=7.5,
                    color="#12343b",
                    weight="bold",
                    zorder=6,
                )

        legend_x = 0.08
        legend_y = 0.91
        axis.text(
            legend_x - 0.03,
            legend_y + 0.04,
            "Ship Cargo",
            fontsize=8.5,
            color="#12343b",
            weight="bold",
            ha="left",
            va="center",
            zorder=10,
        )
        for index, (resource, label) in enumerate((("water", "Water"), ("food", "Food"), ("power", "Power"))):
            y_pos = legend_y - index * 0.055
            axis.scatter(
                legend_x,
                y_pos,
                s=64,
                marker="o",
                color=RESOURCE_COLORS.get(resource, "#264653"),
                edgecolors="#12343b",
                linewidths=0.8,
                zorder=10,
            )
            axis.text(
                legend_x + 0.03,
                y_pos,
                label,
                fontsize=8.2,
                color="#12343b",
                ha="left",
                va="center",
                zorder=10,
            )

    def _draw_resource_panel(self, axis: plt.Axes, cities: Mapping[str, CityState]) -> None:
        self._style_axis(axis, "#f8f2df")
        axis.set_title("City Resource Deck", loc="left", fontsize=13, fontweight="bold")
        ranked_cities = sorted(cities.values(), key=lambda city: (city.blockaded, -self._city_health(city)), reverse=True)[:6]
        labels = [city.name for city in ranked_cities]
        water = [100.0 * city.water / max(city.initial_water, 1.0) for city in ranked_cities]
        food = [100.0 * city.food / max(city.initial_food, 1.0) for city in ranked_cities]
        power = [100.0 * city.power / max(city.initial_power, 1.0) for city in ranked_cities]
        y_positions = list(range(len(ranked_cities)))
        axis.barh(y_positions, water, color="#4aa3a2", height=0.22, label="Water")
        axis.barh([y + 0.24 for y in y_positions], food, color="#8fb339", height=0.22, label="Food")
        axis.barh([y + 0.48 for y in y_positions], power, color="#f4a259", height=0.22, label="Power")
        axis.set_yticks([y + 0.24 for y in y_positions], labels)
        axis.set_xlim(0, 110)
        axis.set_xlabel("Stockpile %")
        axis.grid(axis="x", color="#c7b999", alpha=0.4)
        axis.legend(loc="lower right", ncol=3, frameon=False, fontsize=8)
        axis.invert_yaxis()

    def _draw_threat_panel(
        self,
        axis: plt.Axes,
        history: dict[str, list[float]],
        cities: Mapping[str, CityState],
        pirates: Sequence[PirateFleet],
    ) -> None:
        self._style_axis(axis, "#edf2e1")
        axis.set_title("Threat Monitor", loc="left", fontsize=13, fontweight="bold")
        hours = history["hours"]
        axis.fill_between(hours, history["pirate_ships"], color="#bc4749", alpha=0.35, label="Pirate Ships")
        axis.plot(hours, history["pirate_ships"], color="#8d0801", linewidth=2.0)
        axis.plot(hours, history["blockaded_cities"], color="#386641", linewidth=2.0, label="Blockaded Cities")
        axis.set_xlabel("Hours")
        axis.set_ylabel("Pressure")
        axis.grid(color="#9db08b", alpha=0.35)
        axis.legend(loc="upper left", frameon=False, fontsize=8)

        top_targets = sorted(
            cities.values(),
            key=lambda city: (
                city.blockade_effectiveness,
                sum(pirate.ships for pirate in pirates if pirate.target_city == city.name),
            ),
            reverse=True,
        )[:3]
        summary_lines = []
        for city in top_targets:
            inbound = sum(pirate.ships for pirate in pirates if pirate.target_city == city.name)
            summary_lines.append(f"{city.name}: threat {city.blockade_effectiveness:>4.0%} | hostile ships {inbound:>4.0f}")
        axis.text(
            0.98,
            0.05,
            "\n".join(summary_lines) if summary_lines else "No active pirate lanes.",
            transform=axis.transAxes,
            ha="right",
            va="bottom",
            fontsize=8.5,
            color="#12343b",
            bbox={"boxstyle": "round,pad=0.4", "facecolor": "#f7f4ea", "edgecolor": "#6a994e"},
        )

    def _draw_command_panel(
        self,
        axis: plt.Axes,
        cities: Mapping[str, CityState],
        recent_events: Sequence[str],
        current_hour: float,
    ) -> None:
        self._style_axis(axis, "#f6eadb")
        axis.set_title("Command Console", loc="left", fontsize=13, fontweight="bold")
        axis.set_xticks([])
        axis.set_yticks([])

        total_population = sum(city.population for city in cities.values())
        blockaded = sum(1 for city in cities.values() if city.blockaded)
        average_health = sum(self._city_health(city) for city in cities.values()) / max(len(cities), 1)
        worst_city = min(cities.values(), key=self._city_health)

        cards = [
            ("Sim Time", f"H+{current_hour:05.1f}"),
            ("Cities Blockaded", str(blockaded)),
            ("Civilian Status", f"{average_health:0.0%}"),
            ("Population", f"{total_population:,.0f}"),
        ]

        for index, (title, value) in enumerate(cards):
            col = index % 2
            row = index // 2
            x_pos = 0.04 + col * 0.48
            y_pos = 0.72 - row * 0.20
            card = FancyBboxPatch(
                (x_pos, y_pos),
                0.42,
                0.16,
                boxstyle="round,pad=0.02,rounding_size=0.03",
                linewidth=1.2,
                edgecolor="#8c6a43",
                facecolor="#fff9ef",
            )
            axis.add_patch(card)
            axis.text(x_pos + 0.03, y_pos + 0.10, title.upper(), fontsize=8, color="#7b5e3b", weight="bold")
            axis.text(x_pos + 0.03, y_pos + 0.04, value, fontsize=16, color="#12343b", weight="bold")

        axis.text(0.04, 0.34, f"Critical Port: {worst_city.name}", fontsize=10.5, color="#8d0801", weight="bold")
        axis.text(
            0.04,
            0.29,
            f"Resources {worst_city.current_resources / max(worst_city.initial_resources, 1.0):.0%} | Defense {worst_city.military_strength / max(worst_city.defense, 1.0):.0%}",
            fontsize=9,
            color="#12343b",
        )
        axis.text(0.04, 0.21, "Recent Signal Traffic", fontsize=10.5, color="#7b5e3b", weight="bold")
        console_lines = recent_events[-5:] if recent_events else ["H+000.0  Standing by."]
        axis.text(
            0.04,
            0.18,
            "\n".join(console_lines),
            fontsize=8.7,
            color="#12343b",
            va="top",
            family="monospace",
        )

    def update(
        self,
        history: dict[str, list[float]],
        cities: Mapping[str, CityState],
        pirates: Sequence[PirateFleet],
        merchant_ships: Sequence[MerchantShip],
        recent_events: Sequence[str],
        current_hour: float,
    ) -> None:
        """Refresh the four-panel game-style dashboard."""
        hours = history["hours"]
        if not hours:
            return

        ax_map, ax_resources, ax_threat, ax_console = self.axes.flatten()
        for axis in self.axes.flatten():
            axis.clear()

        self._draw_tactical_map(ax_map, cities, pirates, merchant_ships)
        self._draw_resource_panel(ax_resources, cities)
        self._draw_threat_panel(ax_threat, history, cities, pirates)
        self._draw_command_panel(ax_console, cities, recent_events, current_hour)

        state = "PAUSED" if self.paused else "RUNNING"
        self.status_text.set_text(f"Space/P: pause/resume | Q: quit | State: {state}")
        self.figure.tight_layout(rect=(0.0, 0.03, 1.0, 0.96))
        self.figure.canvas.draw_idle()
        self.figure.canvas.flush_events()

    def wait(self, delay_seconds: float) -> None:
        """Yield to the matplotlib event loop."""
        plt.pause(delay_seconds)