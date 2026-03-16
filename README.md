# Coastal Siege

Coastal Siege now includes a browser-ready strategy game presentation that can be deployed as a static site on Netlify. The browser version runs the same blockade, combat, and population simulation rules, but presents them as a live tactical map with animated pirate ships, campaign-style scoring, command alerts, full-screen support, and downloadable CSV exports.

## Browser Features

- Config-driven city definitions and simulation parameters
- Hourly simulation loop with configurable time step
- Pirate spawns, blockade effects, naval combat, and population updates
- Browser tactical map with animated ship movement and stylized world theater
- Browser map imports a public GeoJSON world outline and falls back to an onboard map if the remote feed is unavailable
- Campaign score, survival framing, highlighted hotspot ports, and command alerts
- Escalating pirate network pressure that spreads between ports over time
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