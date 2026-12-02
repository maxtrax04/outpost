# Weather

Where Outpost's weather, air quality, and alerts come from, and how often it asks.

## Weather providers

| Provider | `OUTPOST_PROVIDER` | API key | Status |
|---|---|---|---|
| Mock (test data) | `mock` | No | Available |
| [Open-Meteo](https://open-meteo.com) | `openmeteo` | No | Available (recommended default) |
| [National Weather Service](https://www.weather.gov/documentation/services-web-api) | `nws` | No | Available (US only, includes alerts) |
| Auto | `auto` | No | Available (MET Norway in the Nordic countries, NWS in the US, elsewhere Pirate Weather if you have a key, otherwise Open-Meteo) |
| [MET Norway](https://api.met.no) | `metno` | No | Available (worldwide, best in the Nordic countries) |
| [Pirate Weather](https://pirateweather.net) | `pirateweather` | Yes (free) | Available (worldwide) |
| [OpenWeatherMap](https://openweathermap.org) | `openweathermap` | Yes (1,000 calls a day free, then billed) | Available (worldwide; never chosen by `auto`) |

## How `auto` chooses

| Your location | Weather from | Filled in from | Alerts (with `OUTPOST_ALERTS_PROVIDER=auto`) |
|---|---|---|---|
| Norway, Sweden, Finland, Denmark, Iceland, the Faroe Islands, Svalbard, Jan Mayen | MET Norway (if it fails: Pirate Weather with a key, then Open-Meteo once the data is stale) | Open-Meteo (visibility, later UV) | MET Norway in Norway; elsewhere Pirate Weather with a key, else none (NWS is not asked) |
| The United States and its territories | National Weather Service (if it fails: Pirate Weather with a key, then Open-Meteo once the data is stale) | Open-Meteo (UV, missing station readings) | National Weather Service |
| Everywhere else, with `OUTPOST_PIRATEWEATHER_API_KEY` set | Pirate Weather (Open-Meteo if it fails) | Open-Meteo, for anything missing | Pirate Weather |
| Everywhere else, without a key | Open-Meteo | (nothing missing) | None |

The Nordic check is done from your coordinates alone; the US check is the National Weather Service answering that it covers them. To always use one provider, set `OUTPOST_PROVIDER` to it.

The National Weather Service asks every client to identify itself, so set `OUTPOST_CONTACT` to an email address or website (Outpost warns at startup if it is missing). NWS does not publish a UV index, so with `nws` alone that field shows `--`. With `auto`, Outpost uses MET Norway in Norway, Sweden, Finland, Denmark, Iceland, the Faroe Islands, Svalbard, and Jan Mayen, where its forecast is at its best; the National Weather Service in the US; and everywhere else Pirate Weather if `OUTPOST_PIRATEWEATHER_API_KEY` is set, otherwise Open-Meteo. When MET Norway or NWS fails, Pirate Weather takes over at once if you have a key. Otherwise the last good data stays on screen (marked degraded) during a short outage, and once it is stale (three missed updates, at least 5 minutes) Open-Meteo takes over until MET Norway or NWS answers again. The Nordic check uses rough areas around those countries, worked out from your coordinates without asking any service, so near a border set `OUTPOST_PROVIDER` yourself if it picks the wrong one. Anything MET Norway or NWS leaves empty (such as visibility from MET Norway, or UV index and any reading a station is missing from NWS) is filled in from Open-Meteo, and the footer credits both sources. MET Norway requires every request to say what is asking (Outpost always sends its project page) and asks for a contact, so set `OUTPOST_CONTACT`; it also requires credit, which the footer gives; its data is shared under CC BY 4.0. Outpost downloads its forecast only when it has changed (MET Norway says when, about every 30 minutes), whatever `OUTPOST_UPDATE_INTERVAL` is. MET Norway sends a forecast rather than station readings, so "now" is the forecast for this hour, visibility shows `--`, and UV index is for a clear sky. Forecast days follow the container's `TZ` setting, so set it to your time zone. Pirate Weather needs a free API key from [pirateweather.net](https://pirateweather.net): sign up, subscribe the key to the forecast API, and set `OUTPOST_PIRATEWEATHER_API_KEY`. The free tier allows 10,000 calls a month, so Outpost asks at most every 10 minutes (about 4,300 a month) whatever `OUTPOST_UPDATE_INTERVAL` is, and if the quota still runs out it waits for the reset instead of asking again. Its alerts come with the forecast; see [Alerts](#alerts). Open-Meteo is free for non-commercial use and requires attribution, which the dashboard footer provides. Each provider has its own terms of use, attribution requirements, and rate limits. Please review them before running Outpost publicly or commercially.

## OpenWeatherMap

`OUTPOST_PROVIDER=openweathermap` uses OpenWeatherMap's One Call API 3.0. It needs an API key from
[openweathermap.org](https://openweathermap.org) with a "One Call by Call" subscription, set in
`OUTPOST_OPENWEATHERMAP_API_KEY`. That subscription gives 1,000 calls a day free, but needs a payment
card on file and bills calls beyond that, so `auto` never uses it. Outpost asks at most every 10 minutes
(at most 144 calls a day), never makes more than 900 calls in a day (counted from midnight UTC, as
OpenWeatherMap does), and only home uses the key: other places get Open-Meteo. To be sure nothing is
ever billed, also set a daily call limit of 1,000 in your OpenWeatherMap account. A refused key is tried
again after 10 minutes, and after "too many requests" Outpost waits an hour. The key has to go in the
request's address, so Outpost never logs that address or puts it in an error message.

**Without a subscription:** set `OUTPOST_OPENWEATHERMAP_PLAN=free` to use OpenWeatherMap's free
services instead, which need only an account (no payment card): the current weather and the 5 day /
3 hour forecast. That is two calls every 10 minutes (at most 288 a day). The free services give less:
the hourly forecast comes in 3-hour steps, each day's high, low, chance, and amount are worked out from
those steps, the dew point is worked out from temperature and humidity, the UV index and the time zone
come from Open-Meteo (the footer credits it), and there are no OpenWeatherMap alerts (`auto` still uses
NWS in the US and MET Norway in Norway). If One Call refuses your key, the error suggests this setting.

OpenWeatherMap recommends its newer One Call API 4.0 for new integrations, but 4.0 needs about three
times as many calls for the same data, so Outpost uses 3.0, which OpenWeatherMap says remains available
with no end date. If OpenWeatherMap starts saying in its answers that 3.0 is being retired (the
`Deprecation` and `Sunset` headers), the log warns once a day, with the date it stops if given. If it
has been switched off (HTTP 410), the dashboard shows the error saying an Outpost update is needed,
and Outpost asks again only once a day.

Every reading comes from the one answer, including UV index, visibility, and precipitation amounts, so
nothing is filled in from Open-Meteo. Its alerts come in the same answer; see [Alerts](#alerts). The
footer credits OpenWeather, as its terms ask.

## Request limits

However short you set `OUTPOST_UPDATE_INTERVAL`, Outpost asks each weather service no more often than this. Between requests, it reuses the service's last answer. The updater lists these limits in its log when it starts.

| Service | Asked at most | Why |
|---|---|---|
| Open-Meteo | Every 15 minutes | Its current conditions change every 15 minutes, and the free tier allows fewer than 10,000 calls a day |
| National Weather Service | Forecast every 15 minutes, station readings every 5, alerts every minute | NWS asks clients to cache; forecasts change about hourly, alerts at any time |
| MET Norway (weather and warnings) | When MET Norway says the data may have changed (about every 30 minutes for the forecast) | Its terms require following the `Expires` header |
| Pirate Weather | Every 10 minutes | The free tier allows 10,000 calls a month |
| OpenWeatherMap | Every 10 minutes, and never more than 900 times a day | 1,000 calls a day are free; more are billed |
| Open-Meteo air quality | Once an hour, a few minutes after the hour | Its values are hourly |

`OUTPOST_UPDATE_INTERVAL` itself is at least 60 seconds; a shorter value is raised to 60, with a warning in the log. A shorter interval than these limits is still useful: alerts and fallbacks are checked on every update.

## Air quality

With `OUTPOST_AIR_QUALITY` on (the default), `weather.json` also has the air quality for the hour
under way: an air quality index, its band (such as "moderate"), fine particles (PM2.5 and PM10),
ozone, and other gases, and pollen in Europe during the season. It comes from the
[Copernicus Atmosphere Monitoring Service](https://atmosphere.copernicus.eu)'s forecasts through
[Open-Meteo's air quality API](https://open-meteo.com/en/docs/air-quality-api), which needs no key;
the footer credits both, as their terms (CC BY 4.0) require. These are model forecasts on a grid
(about 11 km in Europe, 45 km elsewhere), not readings from a monitor near you. The index is the US
AQI in the United States and its territories and the European Air Quality Index everywhere else
(told apart by the place's time zone, which the air quality service reports);
`OUTPOST_AIR_QUALITY_INDEX` picks one for every place. The dashboard shows it under the current
condition ("Air quality 34 Fair", with the index's name and, when there is some, the most pollen).
See "air_quality" in [docs/data-format.md](data-format.md).

## Alerts

The Alerts panel lists active weather warnings. `OUTPOST_ALERTS_PROVIDER` picks where they come from:

- **`auto` (default):** from the weather provider, if it has alerts (`nws`, and `auto` inside the US). If it has none, as with Open-Meteo, Outpost asks the National Weather Service, which covers the US (including Alaska, Hawaii, and the territories). In Norway (including Svalbard and Jan Mayen), they come from MET Norway, which issues Norway's official warnings. Outside the US, if you have set `OUTPOST_PIRATEWEATHER_API_KEY`, alerts come from Pirate Weather. Otherwise the dashboard says alerts are not available rather than claiming there are none. This sends your coordinates to the National Weather Service as well, even outside the US (where it answers that it has no data, which Outpost then remembers for about 30 minutes), except in the Nordic countries, which Outpost recognizes by itself. Use `none` if you don't want that. Set `OUTPOST_CONTACT` too, since NWS asks for it.
- **`nws`:** always from the National Weather Service, whatever the weather provider. Outside the US there are none, and the log says so once.
- **`metno`:** always MET Norway's warnings (MetAlerts), the official ones for Norway, for land (not the gale warnings for sea areas). Outpost works out from your coordinates whether you are in Norway, since MET Norway has no warnings elsewhere; outside Norway there are none, and the log says so once.
- **`pirateweather`:** always from Pirate Weather (needs `OUTPOST_PIRATEWEATHER_API_KEY`). Pirate Weather passes on the official warnings that national weather services publish to the WMO's global alert hub (in Europe through MeteoAlarm), plus the National Weather Service's for the lower 48 US states. Which countries take part changes over time, and an empty list looks the same whether there are no alerts or your country isn't covered, so the dashboard then says "none reported by Pirate Weather" rather than "none". Alerts are in the language the weather service published them in. If you also get the weather from Pirate Weather, the alerts come in the same request and use none of your quota.
- **`openweathermap`:** always from OpenWeatherMap (needs `OUTPOST_OPENWEATHERMAP_API_KEY` and `OUTPOST_OPENWEATHERMAP_PLAN=onecall`, since the free plan has no alerts; home only). With `auto` they are used when the weather comes from OpenWeatherMap too, outside the US and Norway, since they come in the same request. They are the official warnings that national weather services send OpenWeatherMap, which gives no severity, so Outpost works it out from the name ("Warning" is severe, "Watch" moderate, "Advisory" minor, and MeteoAlarm's red, orange, and yellow extreme, severe, and moderate). As with Pirate Weather, an empty list can also mean the country isn't covered, so the dashboard then says "none reported by OpenWeather".
- **`none`:** no alerts.

If the alerts lookup fails while the weather comes through, the dashboard keeps the last alerts it had and shows the degraded warning, so a failed check never looks like "no alerts". The footer names the alerts source when it differs from the weather source.

By default the panel is hidden when there is nothing to show, and a one-line note below the forecast says when alerts were last checked, for example `Alerts: none (checked 2:15 PM)`. Set `OUTPOST_ALERTS_ALWAYS_SHOW=true` to keep the panel visible. Severe and extreme alerts turn the panel red.

To see how alerts look without waiting for real weather, use `OUTPOST_PROVIDER=mock` with `OUTPOST_MOCK_ALERTS=true`: the dashboard then always shows three sample alerts, one each of severe, moderate, and minor.

## Times and sunrise

The dashboard also shows today's sunrise and sunset (or "Midnight sun" / "Polar night" near the poles), calculated in the browser from your coordinates (no weather service needed). Times on the dashboard (sunrise and sunset, "Updated", and when alerts end) are shown as they are at the weather location, in the time zone the weather service reports (or the container's `TZ` setting for MET Norway). When the screen is in a different time zone, the zone is added, as in `4:12 PM GMT+1`, so it is clear whose time it is.
