# Settings

Every Outpost setting. The [README](../README.md#quick-start) shows the few most people need.

All settings are environment variables, set in `.env` (Compose) or in your container template.

| Variable | Default | Description |
|---|---|---|
| `OUTPOST_PROVIDER` | `mock` | Weather data source. See [Weather providers](weather.md#weather-providers). |
| `OUTPOST_PIRATEWEATHER_API_KEY` | *(empty)* | Your free [Pirate Weather](https://pirateweather.net) API key, for `pirateweather`, or for `auto` to use Pirate Weather outside the Nordic countries and the US (and as a fallback there). Keep it private; it is only sent to Pirate Weather. |
| `OUTPOST_OPENWEATHERMAP_API_KEY` | *(empty)* | Your [OpenWeatherMap](https://openweathermap.org) API key with a "One Call by Call" subscription, for `openweathermap`. Only home uses it. Keep it private; it is only sent to OpenWeatherMap. See [OpenWeatherMap](weather.md#openweathermap). |
| `OUTPOST_OPENWEATHERMAP_PLAN` | `onecall` | Which OpenWeatherMap services your key can use: `onecall` (One Call API 3.0, which needs the "One Call by Call" subscription) or `free` (the free services, which need only an account). See [OpenWeatherMap](weather.md#openweathermap). |
| `OUTPOST_ALERTS_PROVIDER` | `auto` | Where official alerts come from: `auto` (the weather provider's own; else NWS in the US; else MET Norway in Norway; else OpenWeatherMap when the weather is from it; else Pirate Weather when you have a key), `nws`, `metno`, `pirateweather`, `openweathermap`, or `none`. See [Alerts](weather.md#alerts). |
| `OUTPOST_THEME` | `retro-crt` | Dashboard look. See [Themes](../README.md#themes). |
| `OUTPOST_THEME_SWITCHER` | `true` | Show the on-screen button for the panel with the location search, themes, and display options. Set `false` for a kiosk display. |
| `OUTPOST_COMMUNITY_THEMES` | (empty) | Community themes to download when the container starts, as `username/theme` separated by commas. See [Community themes](display.md#community-themes). |
| `OUTPOST_COMMUNITY_THEMES_REF` | `main` | Which version of the community themes to download: a branch, tag, or commit. |
| `OUTPOST_EFFECTS` | `full` | `reduced` turns off scanlines, glow, and animation for everyone. See [Reduced effects](display.md#reduced-effects). |
| `OUTPOST_EFFECTS_TOGGLE` | `true` | Show the "Reduced effects" checkbox in the theme panel. Set `false` so viewers cannot change `OUTPOST_EFFECTS`. |
| `OUTPOST_AUTO_DIM` | `true` | Dim the display at night. See [Day/night dimming](display.md#daynight-dimming). |
| `OUTPOST_DIM_LEVEL` | `0.35` | Night brightness, from `0.05` (very dark) to `1` (no dimming). |
| `OUTPOST_DIM_MODE` | `sun` | `sun` follows sunset and sunrise; `schedule` uses fixed times. |
| `OUTPOST_DIM_START` / `OUTPOST_DIM_END` | `22:00` / `06:00` | Night window for `schedule` mode (24-hour `HH:MM`). |
| `OUTPOST_CLOCK` | `auto` | `12` shows times like 1:05 PM, `24` like 13:05, on every theme. `auto` follows the viewing browser's language, not the device's 12/24-hour clock setting (browsers do not share it), so a browser in US English shows 12-hour times. Each screen can also choose with the "24-hour clock" checkbox in the theme panel (saved in that browser), or `?clock=12` / `?clock=24` in the address. |
| `OUTPOST_CLOCK_TOGGLE` | `true` | Show the "24-hour clock" checkbox in the theme panel. Set `false` so viewers cannot change `OUTPOST_CLOCK`. |
| `OUTPOST_SUBTITLE` | *(empty)* | Optional line under the title. Empty hides it; `{date}` and `{time}` show the current date and time. |
| `OUTPOST_HOURLY` | `true` | The hourly forecast at the top of the forecast panel: the next hours with their temperature and chance of rain. `false` hides it. |
| `OUTPOST_HOLIDAYS` | `true` | A small surprise on the dashboard at Christmas. `false` turns it off. See [Holidays](display.md#holidays). |
| `OUTPOST_AIR_QUALITY` | `true` | Air quality and pollen on the dashboard and in `weather.json`, from the Copernicus Atmosphere Monitoring Service's forecasts through Open-Meteo. `false` turns it off. See [Air quality](weather.md#air-quality). |
| `OUTPOST_AIR_QUALITY_INDEX` | `auto` | `us` (US AQI) or `european` (European Air Quality Index); `auto` uses the US AQI in the US and its territories and the European one everywhere else. |
| `OUTPOST_ALERTS_ALWAYS_SHOW` | `false` | `false` hides the Alerts panel when there are none; `true` always shows it. See [Alerts](weather.md#alerts). |
| `OUTPOST_MOCK_ALERTS` | `false` | With the `mock` provider, `true` always includes sample alerts (one of each severity), for trying how alerts look. See [Alerts](weather.md#alerts). |
| `OUTPOST_LOCATION_NAME` | `Goodsprings, NV` | Name shown at the top of the dashboard. |
| `OUTPOST_LATITUDE` | `35.8319` | Latitude in decimal degrees. |
| `OUTPOST_LONGITUDE` | `-115.4328` | Longitude in decimal degrees. |
| `OUTPOST_LOCATION_SEARCH` | `true` | Whether screens may show places other than home. See [Other places](places.md#other-places). |
| `OUTPOST_LOCATION_LIMIT` | `30` | Weather fetches an hour for places other than home, all of them together (0 or more). See [Other places](places.md#other-places). |
| `OUTPOST_LOCATION_PIRATEWEATHER` | `true` | Whether other places may use the Pirate Weather key, only from the quota home won't need before the monthly reset. `false` keeps it for home. |
| `OUTPOST_MAP` | `false` | Show a map of the place shown, drawn from OpenStreetMap. Needs `OUTPOST_CONTACT` with the default tile server. See [Map](map.md#map). |
| `OUTPOST_MAP_ZOOM` | `7` | How close the map is: 4 (a large region) to 12 (a town). |
| `OUTPOST_MAP_TILES` | *(OpenStreetMap)* | Another server for the map's vector tiles, such as `https://tiles.example.org/{z}/{x}/{y}.mvt`. It must use the Shortbread schema. |
| `OUTPOST_MAP_RADAR` | `true` | Rain radar on the map: NOAA in the US, RainViewer elsewhere. See [Map](map.md#map). |
| `OUTPOST_MAP_RADAR_LOOP` | `false` | Play the past 2 hours of radar as a loop instead of showing the latest frame (never on ePaper or with reduced effects). |
| `OUTPOST_SENSORS` | *(empty)* | Home Assistant entities or MQTT topics for the sensor panel, separated by commas, such as `sensor.living_room_temperature, Garage=binary_sensor.garage_door, Shed=mqtt:shed/temperature`. See [Sensors](sensors.md#sensors) and [MQTT](sensors.md#mqtt). |
| `OUTPOST_POWER_HOME` | *(empty)* | Home Assistant entity (or `mqtt:` topic) with the home's power use, for the power panel. See [Power](sensors.md#power). |
| `OUTPOST_POWER_SOLAR` | *(empty)* | Entity with solar production. |
| `OUTPOST_POWER_GRID` | *(empty)* | Entity with grid power, positive when importing and negative when exporting. |
| `OUTPOST_POWER_GRID_INVERT` | `false` | `true` for a grid meter that counts exports as positive. |
| `OUTPOST_POWER_BATTERY` | *(empty)* | Entity with the battery's charge in percent. |
| `OUTPOST_SENSORS_INTERVAL` | `10` | Seconds between sensor and power readings from Home Assistant (at least 5). MQTT readings arrive when they change. |
| `OUTPOST_HA_URL` | *(empty)* | Your Home Assistant, such as `http://homeassistant.local:8123`, for the sensors and power. Not needed in the add-on. |
| `OUTPOST_HA_TOKEN` | *(empty)* | A long-lived access token for `OUTPOST_HA_URL`. Keep it private; it is only sent to Home Assistant. Not needed in the add-on. |
| `OUTPOST_MQTT_HOST` | *(empty)* | Your MQTT broker, such as `mqtt.local` or `192.168.1.20`, for `mqtt:` readings. See [MQTT](sensors.md#mqtt). The add-on uses the Mosquitto broker add-on when this is empty. |
| `OUTPOST_MQTT_PORT` | `1883` | The broker's port (`8883` by default with TLS). |
| `OUTPOST_MQTT_USERNAME` | *(empty)* | The broker login, if it needs one. |
| `OUTPOST_MQTT_PASSWORD` | *(empty)* | The broker password. Keep it private; it is only sent to the broker. |
| `OUTPOST_MQTT_TLS` | `false` | `true` to connect with TLS. The broker's certificate must be valid for `OUTPOST_MQTT_HOST`. |
| `OUTPOST_UNITS` | `imperial` | `imperial` (°F, mph, inHg, miles) or `metric` (°C, km/h, hPa, km), for the dashboard and `weather.json`. |
| `OUTPOST_UPDATE_INTERVAL` | `60` | Seconds between data updates (at least 60). Each weather service is still asked no more often than it allows; see [Request limits](weather.md#request-limits). |
| `OUTPOST_CONTACT` | *(empty)* | Your email address or website, so weather services can reach you. Recommended for `nws`, `metno`, and `auto` (and NWS alerts). It is sent in the User-Agent header, after the project page that Outpost always includes. |
| `OUTPOST_USER_AGENT` | *(empty)* | Advanced: replaces the whole User-Agent (normally `Outpost/<version> (<contact>; +https://github.com/maxtrax04/outpost)`). |
| `OUTPOST_FRAME_ANCESTORS` | *(empty)* | Comma-separated list of sites allowed to show Outpost in a frame, such as `http://homeassistant.local:8123` for a Home Assistant webpage card. Empty allows only Outpost itself. See [SECURITY.md](../SECURITY.md#security-headers). |
| `OUTPOST_WEB_PORT` | `8088` | Host port for the web UI (Compose only). |

The defaults point at Goodsprings, NV. Set your own latitude and longitude to see your local weather.
