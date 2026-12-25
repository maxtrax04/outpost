# Themes

A theme is a folder in `web/themes/` with a `theme.css` file that sets a handful of CSS variables
("tokens"). All layout lives in `web/style.css` and only reads those tokens, so a theme never has to
touch the layout.

```
web/themes/
  retro-crt/
    theme.css
  my-theme/
    theme.css
    fonts/       optional: fonts and images that belong to this theme
```

## Choosing a theme

Set `OUTPOST_THEME` in your `.env` (or container settings) to the folder name:

| Value | Look |
|---|---|
| `retro-crt` (default) | Green phosphor terminal, scanlines, glow |
| `amber-terminal` | Single-color amber monochrome monitor |
| `command-center` | Cool blue tactical display, thin borders |
| `modern-dark` | Flat, rounded, no effects; uses system fonts |
| `field-station` | Riveted steel instrument panel with analog dials and hazard stripes |
| `atomic-broadcast` | A 1950s television set: cabinet, test card, and a news crawl for alerts |
| `ink` | Black on white for ePaper displays; no effects |

Restart the container after changing it. The dashboard picks up the change on its next refresh.

To preview a theme without changing anything, add `?theme=name` to the address,
for example `http://localhost:8088/?theme=modern-dark`.

Viewers can also switch themes with the on-screen button in the bottom-left corner. Their choice is
saved in their own browser (local storage) and wins over `OUTPOST_THEME`; "Use server default"
clears it. The address `?theme=` setting wins over both. Set `OUTPOST_THEME_SWITCHER=false` to remove
the button.

If the name is misspelled or the folder has no `theme.css`, Outpost logs a warning and uses `retro-crt`.

More themes, made by other Outpost users, are in the
[outpost-themes](https://github.com/maxtrax04/outpost-themes) repository; see
[Community themes](display.md#community-themes) for how to use them.

## Adding themes without rebuilding

Mount a folder of your own themes at `/config/themes` in the container. Each theme is a folder in it,
laid out exactly like the built-in ones:

```
themes/                 mounted at /config/themes
  sonar/
    theme.css
    grid.svg
```

With Docker Compose, add a line under `volumes:` in `docker-compose.yml`:

```yaml
    volumes:
      - ./data:/data
      - ./themes:/config/themes:ro
```

With plain Docker, add `-v ./themes:/config/themes:ro`. On unRAID, see
[Running on unRAID](install.md#running-on-unraid).

Then:

- Restart the container so the new themes appear in the on-screen switcher, or set
  `OUTPOST_THEME=sonar` to make one the default for everyone. Edits to a theme's files show up when
  the page is reloaded.
- A custom theme with the same name as a built-in one (for example `retro-crt`) replaces it. Any file
  the custom folder does not have is taken from the built-in theme.
- Only theme files are served from the folder: `.css`, fonts (`.woff2`, `.woff`, `.ttf`, `.otf`), and
  images (`.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.avif`, `.svg`). Anything else, and any file or
  folder whose name starts with a dot, is never sent to browsers. Everything that is served can be
  downloaded by anyone who can open the dashboard.
- At startup the log lists the custom themes it found, and explains any folder it had to skip (a name
  with capital letters or spaces, or no `theme.css`).

To try it, copy the example theme from the repository: `cp -r examples/themes/sonar themes/`.
`sonar` is a deep teal theme with a faint grid, and shows how a theme uses a file from its own folder.

### Themes in a username folder

A folder that has no `theme.css` but holds theme folders is a username folder, as in the
[community themes](display.md#community-themes) repository. Its themes are named `<username>/<theme>`:

```
themes/                 mounted at /config/themes
  sonar/                sonar
  maxtrax04/
    weather-desk/       maxtrax04/weather-desk
      theme.css
```

That is how a clone of the community repository works as a mounted folder. A theme there that builds
on a built-in one reaches it one folder further up: `@import url("../../atomic-broadcast/theme.css");`. One that
builds on another theme by the same person uses `../<theme>/`, and the community download brings that theme along.

Themes are looked up in this order, and the first one found wins: the mounted folder, downloaded community
themes (`OUTPOST_COMMUNITY_THEMES`), then the built-in themes. The same goes for each file a theme uses.

## Making a theme

1. Copy the `web/themes/retro-crt/` folder to `web/themes/my-theme/`, or to `my-theme/` in your
   mounted themes folder.
2. Change the values in `my-theme/theme.css`. Folder names may use lowercase letters, numbers, and
   hyphens.
3. Set `OUTPOST_THEME=my-theme`, then restart the container (mounted folder) or rebuild the image
   (`web/themes/`).

Paths in `url(...)` inside `theme.css` are relative to the theme's folder, so a font in
`my-theme/fonts/` is `url("fonts/MyFont.woff2")`.

A theme can only use files served by Outpost: its own folder, `assets/`, or another theme. Fonts and
images from other sites (such as a web font service), `@import` of a remote stylesheet, and `data:` URLs
are blocked by the browser, because of Outpost's Content-Security-Policy (see
[SECURITY.md](../SECURITY.md#security-headers)). Download the file into the theme's folder instead.

### Moving a theme from before 0.5.0

Before 0.5.0 a theme was a single file, `web/themes/my-theme.css`. Those files are no longer loaded,
and Outpost logs a warning for each one at startup. Move the file to `web/themes/my-theme/theme.css`;
the `OUTPOST_THEME` value stays the same. If the theme used `url(...)` paths, add `../` to each one,
or move those files into the theme's folder.

### Theme names in the switcher

The switcher lists every folder in `web/themes/` and the mounted themes folder that has a `theme.css`.
Its label is the text before
the first colon in the file's opening comment, so `/* Retro CRT: green phosphor terminal */` shows as
"Retro CRT". Without such a comment, the folder name is used with hyphens turned into spaces
("my-theme" becomes "My Theme").

### Tokens

| Token | What it controls |
|---|---|
| `--bg` | Page background color |
| `--bg-glow` | Soft light in the middle of the background (use a transparent color for none) |
| `--panel` | Panel background |
| `--cell-bg` | Background of small boxes inside panels |
| `--text` | Main text and icon color |
| `--text-dim` | Secondary text |
| `--accent` | Location name, condition text, highlights |
| `--warn` | Moderate alerts |
| `--danger` | Severe alerts and the warning banner |
| `--danger-bg` | Warning banner background |
| `--border` | Border color |
| `--border-width` | Panel border thickness |
| `--radius` | Corner rounding (`0` is square) |
| `--text-glow` | Text glow (a `text-shadow` value, or `none`) |
| `--icon-glow` | Icon glow (a `filter` value such as `drop-shadow(...)`, or `none`) |
| `--scanlines` | Scanline strength from `0` (off) to `1`. It also sets the strength of the rolling band, a soft band in `--text` that drifts down the screen |
| `--scan-roll` | How long the rolling band takes to cross the screen (default `9s`); `none` stops it |
| `--font-display` | Title and large temperature |
| `--font-body` | Everything else |
| `--title-logo` | `1` shows the Outpost logo as the title, `0` shows the word OUTPOST in `--font-display` |
| `--title-spacing` | Letter spacing of the text title (when `--title-logo` is `0`) |

### Map colors

The map panel (`OUTPOST_MAP`) is drawn on a canvas in these colors, with place names in `--font-body`.
Any CSS color works, including `color-mix()`. A theme that sets none gets the defaults shown, worked out
from its own colors.

| Token | What it colors | Default |
|---|---|---|
| `--map-land` | Land (the background) | `var(--bg)` |
| `--map-water` | Sea, lakes, and rivers | `color-mix(in srgb, var(--text) 16%, var(--bg))` |
| `--map-road` | Main roads | `color-mix(in srgb, var(--accent) 55%, var(--bg))` |
| `--map-border` | Country borders (solid) and state borders (dashed) | `var(--text-dim)` |
| `--map-label` | Place names | `var(--text)` |
| `--map-halo` | The outline that keeps place names readable over roads | `var(--bg)` |
| `--map-marker` | The ring on the place shown | `var(--accent)` |

### Logo

The header shows the Outpost logo, tinted with `--text` and glowing with `--icon-glow`, when a theme sets
`--title-logo: 1`. With `--title-logo: 0` it shows the word OUTPOST in the theme's display font and
`--title-spacing` instead (`modern-dark` does this). Screen readers read "OUTPOST" either way.

To show your own logo, add a rule to your `theme.css` and put the file in the theme's folder. Draw it in
one color (the color is replaced by `--text`) and set its width-to-height ratio:

```css
.title-logo {
    -webkit-mask-image: url("logo.svg");
    mask-image: url("logo.svg");
    aspect-ratio: 3 / 1;
}
```

A theme can also include normal CSS rules for one-off tweaks (see `command-center/theme.css`),
but prefer tokens so your theme keeps working as the layout evolves.

### Decorations and gauges

Tokens change colors and sizes. For frames, plates, stripes, and dials, a theme adds normal CSS rules
that use the hooks below. All of them are optional. The built-in `field-station` and `atomic-broadcast`
themes use most of them and are a good place to start.

**Places to draw.** `::before` and `::after` are free on these elements, and each one is
`position: relative`, so `position: absolute` places a decoration inside it.

| Selector | What it is |
|---|---|
| `.panel` | Every panel. One panel: `[data-panel="header"]`, `"banner"` (the warning banner), `"current"`, `"forecast"`, or `"alerts"` |
| `.detail-box` | Each reading in the current-weather panel. One reading: `[data-metric="humidity"]` (names below) |
| `.forecast-card` | Each forecast day |
| `.hourly-hour` | Each hour in the hourly forecast, a box (`.hourly`, inside `#hourlyPanel.hourly-strip`) at the top of the forecast panel, with `data-icon` (its weather icon) and, on the hour under way, `data-now`. Inside: `.hourly-time`, `.hourly-icon`, `.hourly-temp`, and `.hourly-rain` (`data-missing` when there is no chance to show). The strip shows as many hours as fit on one line (at most 12); set `grid-template-columns` on `.hourly` to change how wide each one is. |
| `.frame` | An empty layer over the whole screen, above the content and scanlines, for a bezel. Set `--frame-inset` (for example `--frame-inset: 32px;` in `:root`) to move the content in from the edges so the bezel does not cover it, and `--frame-inset-bottom` as well for a bezel with a deeper bottom edge |

Decorations must not cover text, and should not catch taps (`.frame` already ignores them).

**Values for gauges.** Each reading is given to CSS as a number from `0` to `1`, so a dial or bar
needs no code. The scale stays the same whatever units the dashboard shows (`OUTPOST_UNITS`), so a needle points to the same place for 32 °F and 0 °C. A value outside the range
stops at `0` or `1`.

| Reading | `data-metric` | Property on the page | `0` | `1` |
|---|---|---|---|---|
| Temperature | `temperature` | `--wx-temperature` | -20 °F (-29 °C) | 120 °F (49 °C) |
| Feels like | `feels-like` | `--wx-feels-like` | -20 °F (-29 °C) | 120 °F (49 °C) |
| Humidity | `humidity` | `--wx-humidity` | 0% | 100% |
| Dew point | `dew-point` | `--wx-dew-point` | -20 °F (-29 °C) | 120 °F (49 °C) |
| Wind | `wind` | `--wx-wind` | 0 mph | 60 mph (97 km/h) |
| Gusts | `gust` | `--wx-gust` | 0 mph | 60 mph (97 km/h) |
| Wind direction | `wind-direction` | `--wx-wind-direction` | from the north (0°) | a full turn (360°) |
| Pressure | `pressure` | `--wx-pressure` | 28.5 inHg (965 hPa) | 31 inHg (1050 hPa) |
| UV index | `uv` | `--wx-uv` | 0 | 11 |
| Visibility | `visibility` | `--wx-visibility` | 0 mi | 10 mi (16 km) |

The element with that `data-metric` also gets the value as `--value` and a `data-gauge` attribute, so
one rule can draw every dial. When a reading is not available, `--value` and `--wx-<name>` are removed
and the element gets `data-missing`. The `sunrise`, `sunset`, and `updated` boxes have a `data-metric`
but no value.

Wind direction is where the wind comes from, as a fraction of a turn, so an arrow needs only
`transform: rotate(calc(var(--wx-wind-direction) * 1turn))`: an arrow drawn pointing up then points to
where the wind comes from. It is on the wind reading itself, `<span id="wind" data-metric="wind-direction">`, which shows
it as a compass point: "SW 12 mph". In calm weather the reading says "Calm" and the direction is
missing.

Some readings are a second line in another box rather than a box of their own. Each is a
`<small class="reading-note …">`, not a `<span>`, so a rule such as `.detail-box span` that sizes the
reading leaves it alone, and each is hidden when it has nothing to say:

| Line | Box | Shows | Class |
|---|---|---|---|
| Gusts | Wind | "Gusts 18 mph", when gusts are stronger than the wind (`data-metric="gust"`) | `wind-gust` |
| Dew point | Humidity | "Dew point 54°F" (`data-metric="dew-point"`) | `dew-point` |
| Reading time | Updated | "Reading from 2:40 PM", when the readings are over an hour old | `reading-time` |

Restyle them all with `.reading-note` or one by its class, or hide one with, for example,
`.dew-point { display: none; }`.

**Air quality.** Under the condition, `#airQualityBox.air-quality` (`data-metric="air-quality"`) reads
"Air quality 34 Fair": a `.air-label`, then the index and its band. Under that, `.air-note` gives the
index's scale and, in Europe during the season, the two most plentiful kinds of pollen
("European AQI · Pollen: grass 49, birch 12"), each part a `.air-part` kept on one line. It is hidden
when there is no air quality (`OUTPOST_AIR_QUALITY=false`, or none for the place). It has
`data-level`, from `0` (good) to `5` (the worst) on either scale, and `data-category` (such as
`moderate`; see "air_quality" in [data-format.md](data-format.md)), so a theme can color it by band:
`.air-quality[data-level="3"] { color: var(--danger); }`. The page gets `--wx-air-quality` and the
element `--value`, the level as `0` to `1`. It is not a reading box and has no `data-gauge`, so a rule
that draws a dial in every reading leaves it alone. It is in the same column as the temperature, so in
a wide layout it adds no height; fitted to a screen, it wraps to that column's width.

Each forecast card gets `--wx-high` and `--wx-low` (same scale as temperature), `--wx-rain` (chance of
rain, 0 to 100%), `--wx-amount` (expected rain or snow, as water, 0 to 1 inch or 25.4 mm), and `--wx-uv`.
The amount is also written after the chance of rain (`.forecast-amount` inside `.forecast-rain`, such
as " · 0.30 in") on days when some is expected.

For example, a needle in the corner of every reading that has a value:

```css
.detail-box[data-gauge]:not([data-missing])::after {
    content: "";
    position: absolute;
    right: 14px;
    bottom: 10px;
    width: 2px;
    height: 16px;
    background: var(--accent);
    transform-origin: bottom center;
    transform: rotate(calc(-90deg + var(--value) * 180deg));
}
```

Images a theme draws with (a dial face, a bezel, a stripe tile) go in its folder, like any other file.
For a frame that fits any screen shape, use `border-image` with a nine-slice image: its corners keep
their size and its edges stretch, so one file works on a phone, a portrait tablet, and a wide screen.

### Fit to screen

A theme can have the whole dashboard fit the screen of a tablet or wall display without scrolling.
Every built-in theme does. Set these in its `:root`:

| Token | What it does |
|---|---|
| `--fit-screen` | `1` turns fitting on |
| `--fit-width` | How wide the page may get while fitting (default `1200px`; `100vw` uses the full width) |
| `--fit-max-scale` | How much the page may grow on big screens, from `1` (the default: shrink only) to `4` |
| `--fit-min-scale` | How far the page may shrink, from `0.55` (the default) to `1`. A page that would need more keeps its normal layout and scrolls |

While it is on, `<html>` has `data-fit="on"` and `--fit-scale` (the scale in use), and `<main>` is zoomed
by that scale. It never shrinks below `0.55`, because tiny text is worse than scrolling: a screen that
would need more gets the normal layout and scrolls. Phones (screens narrower than 600 px) always get the
normal layout. Add `?fit=on` or `?fit=off` to the address to try it with any theme.

While fitting, the page is laid out for one screen (the "Screen layout" rules at the end of `style.css`):

- The header is one line: the logo on the left, the place on the right.
- The readings sit beside the temperature when there is room, and under it when not. The temperature,
  icon, and condition have fixed sizes, since the page is scaled anyway.
- In portrait, the page is one column as tall as the screen, and the map takes the height left over.
- In landscape, with the map, sensors, power, or alerts shown, the page has two columns: the current
  conditions, the forecast (with the hourly strip), and power on the left; the map, the sensors, and the alerts (whichever are
  shown) on the right. The map fills its column (at least `--map-min-height`, default `180px`).
- Power and sensors are in `#homePanels`. Outside landscape fitting they sit side by side when there is
  room; in landscape fitting it is `display: contents`, so each panel has its own grid area (`power` and
  `sensors`).

Those rules use `:where()`, so they are as easy to override as the base styles: a theme's own rule for
`.header`, `.current`, and so on wins. A theme that moves a panel out of the page (as `atomic-broadcast`
pins its alerts to the bottom of the screen) should adjust the grid for it; see that theme for an example.

Anything inside `<main>` with `position: fixed` is zoomed too, so divide its offsets by the scale, for
example `bottom: calc(10px / var(--fit-scale, 1))`. `.frame` is outside `<main>` and is never zoomed.

### Page state

These attributes on `<html>` let a theme react to the page's state with selectors such as
`:root[data-signal="offline"] .frame::after`.

| Attribute | Values |
|---|---|
| `data-theme` | The theme in use |
| `data-signal` | The weather data: `waiting` (not loaded yet), `ok`, `degraded` (old or partial data, such as the last good data kept after a failed update), or `offline` (the data could not be read) |
| `data-effects` | `full` or `reduced` (see [Reduced effects](#reduced-effects)) |
| `data-clock` | `12`, `24`, or `auto` (the browser's language decides) |
| `data-holiday` | `christmas` while the [holiday lights](#holiday-lights) are up; absent otherwise |
| `data-fit` | `on` while [fitting to the screen](#fit-to-screen) |

### Sensors

The sensor panel (`#sensorsPanel`, shown when `OUTPOST_SENSORS` lists readings) holds `.sensor` tiles in
`#sensors` (a `.sensor-list` grid). Each tile is also a `.detail-box`, so it already looks like the weather
readings, with the label, a `<br>`, and the value in a `.sensor-value` span. For styling some of them on
their own, each tile has:

| Attribute | Values |
|---|---|
| `data-metric` | `sensor` |
| `data-sensor-kind` | `number`, `binary` (on or off), or `text` |
| `data-device-class` | Home Assistant's device class, such as `temperature`, `door`, or `motion` (absent when there is none) |
| `data-state` | `on` or `off`, for on/off sensors |
| `data-missing` | Present when there is no reading (the value shows `--`) |

For example, `.sensor[data-device-class="door"][data-state="on"] { border-color: var(--warn); }` marks
open doors.

### Power

The power panel (`#powerPanel`, shown when an `OUTPOST_POWER_*` setting is set) holds `.power` tiles in
`#power` (a `.sensor-list.power-list`, kept on one row), in the order home, solar, grid, battery. Like the
sensor tiles, each is a `.detail-box` with the label, a `<br>`, and the value in a `.sensor-value` span.

| Attribute or element | What |
|---|---|
| `data-metric` | `power-home`, `power-solar`, `power-grid`, or `power-battery` |
| `data-power-role` | `home`, `solar`, `grid`, or `battery` |
| `data-direction` | On the grid tile: `import`, `export`, or `idle` |
| `.power-direction` | On the grid tile: a `.reading-note` that says Importing, Exporting, or Idle |
| `data-gauge` and `--value` | On the battery tile: its charge from 0 to 1, like the weather gauges, so a theme's gauge style shows it |
| `.power-bar` | On the battery tile: a bar filled to `--value`. A theme that draws its own gauges can hide it with `.detail-box .power-bar { display: none; }`, as `field-station` and `atomic-broadcast` do |
| `data-missing` | Present when there is no reading |

For example, `.power[data-direction="export"] .sensor-value { color: var(--accent); }` colors the grid
when it is exporting.

### Alerts

Each alert is a `.alert-item` (also a `.detail-box`) with a `.severity-<level>` class: `extreme`, `severe`,
`moderate`, `minor`, or `unknown`. Inside it are `.alert-title`, `.alert-description`, and `.alert-expires`
(when it is: "Until <end>", or "From <start> until <end>" for one that hasn't started), separated by `<br>`.
An alert that hasn't started yet also gets `data-upcoming`, so a theme can show it more quietly, for
example `.alert-item[data-upcoming] { opacity: 0.7; }`. The alerts panel (`#alertsPanel`) gets `.alert-active`
when any alert is severe or extreme. `#alerts` gets `--alert-chars`, the amount of alert text, so a theme
that scrolls alerts like a news crawl can keep the speed readable, for example
`animation-duration: calc(var(--alert-chars) * 0.12s)`.

With no alerts, the page shows one of two quiet states, depending on `OUTPOST_ALERTS_ALWAYS_SHOW`:

- `true`: the panel stays, with a "no active alerts" line and no `.alert-item`. Select it with
  `#alertsPanel:not(:has(.alert-item))`.
- `false`: the panel is hidden, and a one-line note, `#alertsStatus`, says when alerts were last checked.

To see how a theme shows alerts, run the mock provider with `OUTPOST_MOCK_ALERTS=true`. It always includes
one severe, one moderate, and one minor alert.

### Holiday lights

At Christmas (see [Holidays](display.md#holidays)) a string of lights, `#holidayLights`, hangs around the
screen, in front of `.frame`, and the December 25 forecast card gets `data-holiday="christmas"` and a small
`.holiday-tree`. Preview them with `?holiday=christmas`. A theme needs to do nothing for them, but may set:

| Token | What |
|---|---|
| `--holiday-1` to `--holiday-4` | The bulb colors (the tree's baubles use 1, 2, and 4) |
| `--holiday-wire`, `--holiday-outline` | The wire and caps, and an outline around each bulb (none by default) |
| `--holiday-halo` | The strength of the glow around each bulb, 0 to 1 |
| `--holiday-twinkle` | Each bulb's `animation`, or `none`. Outpost gives every bulb a random duration and delay |
| `--holiday-tree`, `--holiday-trunk`, `--holiday-star` | The tree's colors |

### Reduced effects

When effects are reduced (see [Reduced effects](display.md#reduced-effects)), the page has
`data-effects="reduced"` on `<html>`. Outpost then sets `--scanlines: 0`, `--text-glow: none`, and
`--icon-glow: none` over any theme, and stops all animations and transitions. A theme does not need to
do anything for those.

If a theme adds its own effects, such as a flicker, a glowing bezel, a moving needle, or a busy background
image, turn them off there too:

```css
:root[data-effects="reduced"] .frame { box-shadow: none; }
:root[data-effects="reduced"] body { background-image: none; }
```

Decorations that do not move, such as a plain bezel or a dial face, can stay.

### Fonts in themes

Only use fonts you can legally ship. The bundled Share Tech Mono is available to every theme,
and system font stacks (like `modern-dark` uses) need no files at all. If your theme needs another
font, put it in the theme's folder (for example `my-theme/fonts/`) with its license file beside it,
and list it in `THIRD_PARTY.md`. A font several themes share can go in `assets/fonts/` instead
(see `assets/fonts/README.md`).

### Icons

Weather icons are tinted with `--text` and glow with `--icon-glow`, so a theme changes their
color without any extra work.

## Sharing your theme

To share a theme with other Outpost users, add it to the
[community themes](https://github.com/maxtrax04/outpost-themes) repository: a folder named after your
GitHub username, with the theme, a README, and a screenshot. Its
[CONTRIBUTING.md](https://github.com/maxtrax04/outpost-themes/blob/main/CONTRIBUTING.md) has the steps and
rules, and checks run on every pull request. Everyone can then download it with
`OUTPOST_COMMUNITY_THEMES=<your-username>/<theme>`.
