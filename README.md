# Coastal Siege

Coastal Siege now includes a browser-ready strategy game presentation that can be deployed as a static site on Netlify. The browser version mirrors the same high-level simulation ideas (resources, trade convoys, piracy, and population pressure) and presents them as a live tactical map with animated ships, campaign-style scoring, command alerts, full-screen support, and downloadable CSV exports.

## Browser Features

- Config-driven city definitions and simulation parameters
- Hourly simulation loop with configurable time step
- Pirate spawns, convoy raiding, and population updates
- Browser tactical map with animated ship movement and stylized world theater
- Browser map imports a public GeoJSON world outline and falls back to an onboard map if the remote feed is unavailable
- Campaign score, survival framing, highlighted hotspot ports, and command alerts
- Intel-point economy with upgrade tree for surveillance, escorts, response, and resilience
- HUD panels for critical ports, macro stats, featured ports, and signal-log events
- Mini live charts for population and pirate pressure
- Downloadable CSV export staged hourly in the browser
- Controls for pause or resume, reset, simulation step size, playback speed, and full-screen mode
- Responsive layout for laptop, tablet, and smartphone screens
- Static deployment support through Netlify via [netlify.toml](netlify.toml)

## Run In Browser

You can preview the browser version by serving the [web](web) folder with any static file server. One simple option is:

```powershell
python -m http.server 8080 -d web
```

Then open `http://localhost:8080`.

## Netlify Deploy

This repo already includes [netlify.toml](netlify.toml), so Netlify can publish the [web](web) folder directly as a static site.

## Python Version

The original Python simulation is still available if you want the desktop matplotlib version.

Install dependencies and launch it with:

```powershell
pip install -r requirements.txt
python main.py --config config.json
```

## Python Tests

Run the mathematical model tests with:

```powershell
python -m unittest discover -s tests -p "test_*.py"
```

## How It Works (More Detailed)

### Core State
- Each city tracks `population`, `water`, `food`, `power`, and `defense` (plus a mutable `militaryStrength` in the browser version).
- City health/population changes are driven by total resources (scarcity increases mortality).

### Trade / Resources
- Each city defines which resources it **exports** and which it **imports**.
- Exported resources slowly **regenerate** over time (production), capped at a multiple of the city’s initial stockpile. This keeps trade sustainable and prevents the world from going permanently “silent”.
- Merchant convoys spawn periodically:
	- A convoy picks an origin city and one exported resource.
	- Cargo is removed from the origin city immediately (represents loading + allocation).
	- The convoy travels toward a destination city that imports that resource, preferring cities that are **most short** on that resource (simple trade contracts / demand targeting).
	- On arrival and after an unloading dwell time, the cargo is added to the destination city.
	- Each convoy also gets an **escort strength** derived from the destination’s defense (and a few global parameters). Escorts reduce the chance that pirates successfully sink the convoy.

### Ship Appearance / Lifetime
- Merchant ships follow a simple lifecycle: **load → sail → unload → despawn**.
- This makes ships remain visible longer (they do not instantly pop in/out):
	- While **loading**, they stay at the origin port.
	- While **sailing**, they interpolate between origin and destination.
	- While **unloading**, they remain at the destination port before being removed.
- Ships are drawn with:
	- A **flag** (from the origin city)
	- A **resource color** (water/food/power)

### Pirates (Attack Ships, Not Cities)
- Pirate fleets **never** blockade or attack cities directly (no city resource drain, no city defense damage, no city blockade state).
- Pirate fleets operate only against **merchant convoys**: they raid ships that are sailing toward a destination.
- If a convoy despawns (delivered/sunk) while pirates are hunting it, pirates **retarget** another active convoy if one exists.
- The city impact is indirect: lost convoys reduce incoming imports, which can push cities into resource scarcity.

### Exports / CSV
- Both Python and browser versions export hourly snapshots.
- The export now includes merchant-ship counters per city (`merchant_ships_en_route`, `merchant_ships_arrived`) and a global sunk total (`merchant_ships_sunk_total`).