<p align="center"><img src="docs/images/logo-banner.svg" alt="Outpost logo: a riveted stencil plate reading OUTPOST" width="480"></p>

# Outpost

[![CI](https://github.com/maxtrax04/outpost/actions/workflows/ci.yml/badge.svg)](https://github.com/maxtrax04/outpost/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/maxtrax04/outpost)](https://github.com/maxtrax04/outpost/releases/latest)
[![License: MIT](https://img.shields.io/github/license/maxtrax04/outpost)](LICENSE)

A self-hosted dashboard platform for weather, alerts, sensors, power monitoring, and telemetry, with themeable HUD-style displays.

> **Status:** stable releases from 2026.12.0, with calendar versions (`YEAR.MONTH.FIX`). Weather comes from Open-Meteo, the National Weather Service, MET Norway, Pirate Weather, or OpenWeatherMap, or a built-in mock source for trying it out. A change that needs something done when you upgrade is listed under "Breaking changes" in the [CHANGELOG](CHANGELOG.md), with the steps.

<p align="center">
<img src="docs/images/themes/retro-crt.png" alt="Outpost on a wide screen in the Retro CRT theme: current conditions, an hourly strip, a 5-day forecast, a map with radar, and an alert" width="640">
<img src="docs/images/phone.png" alt="Outpost on a phone in the Retro CRT theme" width="185">
</p>
<p align="center"><sub>The default theme on a wall display and a phone, with sample weather for the example location. More in <a href="#themes">Themes</a>.</sub></p>

## Features

- One container: one image, one port, one data folder
- Current conditions, an hourly strip, a 5-day forecast, official alerts, and air quality, from the weather service you choose ([Weather](docs/weather.md))
- A map with rain radar ([Map](docs/map.md)), and the weather for other places from a search or your phone's location ([Other places](docs/places.md))
- Your Home Assistant or MQTT sensors and home power beside the weather ([Sensors](docs/sensors.md))
- Seven themes built in, from green-phosphor terminals to a 1950s television and black-on-white for ePaper, plus community themes or your own, with no rebuild ([Display](docs/display.md))
- Fits wall displays, tablets, and phones, and dims itself at night
- Works with Home Assistant: an add-on (experimental), a dashboard card, and sensors from its data ([Home Assistant](docs/home-assistant.md))
- A documented, versioned `weather.json` for other tools ([data format](docs/data-format.md)), a health check, and a warning when data is old or a service is down

## Quick start

Requires Docker and Docker Compose.

```bash
git clone https://github.com/maxtrax04/outpost.git
cd outpost
cp .env.example .env      # then edit .env (location, units, provider)
docker compose up -d --build
```

Open `http://localhost:8088`. Logs: `docker logs -f outpost`. Stop: `docker compose down`.

The settings most people change, in `.env`:

| Setting | What it does |
|---|---|
| `OUTPOST_LOCATION_NAME`, `OUTPOST_LATITUDE`, `OUTPOST_LONGITUDE` | Your place (the defaults are Goodsprings, NV) |
| `OUTPOST_PROVIDER` | Where the weather comes from: `openmeteo` (no key), `auto` (the best service for your region), and [more](docs/weather.md) |
| `OUTPOST_UNITS` | `imperial` or `metric` |
| `OUTPOST_THEME` | The look; see [Themes](#themes) |
| `OUTPOST_CONTACT` | Your email or website, which the National Weather Service, MET Norway, and the map ask for |

Every setting is in [Settings](docs/settings.md).

**Other ways to run it:**

- **unRAID:** search for Outpost in the **Apps** tab ([details](docs/install.md#running-on-unraid)).
- **Home Assistant:** the add-on ([how](docs/home-assistant.md)).
- **The published image**, without building: `ghcr.io/maxtrax04/outpost:latest`, for amd64 and arm64 ([how](docs/install.md#run-the-published-image)).

## Themes

Set `OUTPOST_THEME`, or pick one on any screen with the button in the bottom-left corner. More themes are in the [community themes](docs/display.md#community-themes), and you can [make your own](docs/themes.md).

| `retro-crt` | `amber-terminal` |
|---|---|
| ![Retro CRT theme](docs/images/themes/retro-crt.png) | ![Amber Terminal theme](docs/images/themes/amber-terminal.png) |
| `command-center` | `modern-dark` |
| ![Command Center theme](docs/images/themes/command-center.png) | ![Modern Dark theme](docs/images/themes/modern-dark.png) |
| `field-station` | `atomic-broadcast` |
| ![Field Station theme](docs/images/themes/field-station.png) | ![Atomic Broadcast theme](docs/images/themes/atomic-broadcast.png) |
| `ink` | |
| ![Ink theme, black on white for ePaper](docs/images/themes/ink.png) | |

The pictures use sample weather for the example location; `scripts/screenshots.sh` takes them again.

## Guides

| Guide | What's in it |
|---|---|
| [Settings](docs/settings.md) | Every setting, with its default |
| [Installing and running](docs/install.md) | The published image, where data is kept, and unRAID |
| [Weather](docs/weather.md) | The weather services, how `auto` chooses, OpenWeatherMap, request limits, air quality, and alerts |
| [Other places](docs/places.md) | Searching for places, pinning a screen to one, and "Use my location" (with HTTPS) |
| [Map](docs/map.md) | The map and rain radar |
| [Sensors](docs/sensors.md) | Home Assistant sensors, home power, and MQTT |
| [Display](docs/display.md) | Choosing themes, community themes, reduced effects, phones and tablets, ePaper, and night dimming |
| [Home Assistant](docs/home-assistant.md) | The add-on, a dashboard card, and Home Assistant sensors from Outpost's data |
| [Making themes](docs/themes.md) | Writing your own theme |
| [Data format](docs/data-format.md) | `weather.json`, for other tools |

## Contributing

Issues and pull requests are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) first; it covers setting up, running the tests, the privacy rules (never post your real location), and the content rules. To report a security problem, see [SECURITY.md](SECURITY.md). Where Outpost is going is in [ROADMAP.md](ROADMAP.md), and what changed in [CHANGELOG.md](CHANGELOG.md).

## License

Outpost is released under the [MIT License](LICENSE).

Weather data remains subject to each provider's own terms, and any third-party fonts or icons you add keep their own licenses.
