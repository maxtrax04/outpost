# Display

Themes, screens, ePaper, and night dimming. The built-in themes are pictured in the [README](../README.md#themes); making your own is in [themes.md](themes.md).

## Choosing a theme

Seven themes are included: `retro-crt` (default), `amber-terminal`, `command-center`, `modern-dark`, `field-station` (a steel instrument panel with dials), `atomic-broadcast` (a 1950s television set), and `ink` (black on white, for ePaper; see [ePaper displays](#epaper-displays)). Set `OUTPOST_THEME` to choose the default for everyone, or add `?theme=name` to the address to preview one. More themes are in the [community themes](#community-themes) repository.

Anyone viewing the dashboard can also pick a theme with the small button in the bottom-left corner (it is faint until you hover or tap it). The choice is remembered in that browser only, with a "Use server default" option to undo it. Set `OUTPOST_THEME_SWITCHER=false` to remove the button, for example on a wall display.

Themes are small CSS files, so making your own is easy. Mount a folder of your own themes at `/config/themes` to add them without rebuilding the image; [examples/themes/](../examples/themes/) has one to start from. See [docs/themes.md](themes.md).

## Community themes

More themes, made by Outpost users, are in the [outpost-themes](https://github.com/maxtrax04/outpost-themes) repository. Each is named after the person who made it, such as `maxtrax04/weather-desk`, and shows in the theme switcher by its name alone (with the username added only if two themes share a name).

List the ones you want, and Outpost downloads them when the container starts:

```
OUTPOST_COMMUNITY_THEMES=maxtrax04/weather-desk,maxtrax04/wristcomp
```

- They are downloaded once per start, not again while it runs, so restart the container to get updates. They are kept in your data volume, so after the first download they keep working with no internet. If a download fails, Outpost uses the copies it has, logs one warning, and carries on; nothing waits for it.
- Themes you take off the list are removed at the next start. A theme that builds on another theme by the same person (such as `maxtrax04/weather-desk-live` on `maxtrax04/weather-desk`) brings it along automatically.
- Use one with `OUTPOST_THEME=maxtrax04/weather-desk` or `?theme=maxtrax04/weather-desk`, like any other theme.
- `OUTPOST_COMMUNITY_THEMES_REF` picks a version of the repository (a branch, tag, or commit) instead of the latest.
- Themes are only CSS, fonts, and images, and Outpost's security headers stop them from running scripts or loading anything from other sites.

To use community themes with no internet at all, clone the repository and mount it as your custom themes folder instead: `- ./outpost-themes:/config/themes:ro`. Themes in it keep the same names. Your own themes can sit beside them.

## Reduced effects

Scanlines, glow, and animation can be turned off in every theme, which helps readability and slow wall tablets:

- **For everyone:** set `OUTPOST_EFFECTS=reduced`.
- **Automatically:** a device set to reduce motion (in its accessibility settings) gets reduced effects.
- **Per browser:** the "Reduced effects" checkbox in the theme panel turns them off or back on in that browser, and wins over the two above. "Use server default" forgets it. Set `OUTPOST_EFFECTS_TOGGLE=false` to remove the checkbox, so everyone gets `OUTPOST_EFFECTS`. The checkbox is in the theme panel, so `OUTPOST_THEME_SWITCHER=false` removes it too.
- **To preview:** add `?effects=reduced` (or `?effects=full`) to the address.

## Holidays

On December 24 and 25 (by the date at the location shown), a string of Christmas lights goes up around the edge of the screen, in every theme. December 25 also gets a small tree in the forecast, as soon as that day is in view.

- The lights twinkle at random, each bulb at its own pace. With [reduced effects](#reduced-effects) they stay lit without twinkling or glowing, and on the `ink` theme they are black and white and hold still.
- To turn it all off, set `OUTPOST_HOLIDAYS=false`.
- To see it on any day, add `?holiday=christmas` to the address (`?holiday=off` hides it).

## Phones, tablets, and tall screens

The dashboard adapts to the screen. Tablets, wall displays, and wide screens get the whole dashboard on one screen without scrolling, in every built-in theme: a one-line header, and in landscape the current conditions and forecast on the left with the map and alerts on the right; in portrait the map takes the height left over. Everything is scaled to fill the screen. Phones get a compact layout that scrolls, with the forecast as one row per day. Notches and rounded corners are respected.

**Add it to your home screen** to open it like an app, without browser bars:

- **iPhone or iPad (Safari):** tap Share, then Add to Home Screen.
- **Android (Chrome):** open the menu, then Add to Home screen (or Install app).

Outpost provides the icon and settings for this. Note that browsers only offer a full "Install app" prompt over HTTPS; on a plain `http://` address on your home network, Add to Home Screen still works but creates a shortcut.

## ePaper displays

ePaper screens use very little power, which suits a dashboard on the wall. Open the `ink` theme on that screen only by adding `?theme=ink` to its address (for example `http://outpost.local:8088/?theme=ink`), so your other screens keep their own theme.

- `ink` is pure black on white, so it suits black-and-white panels. Severe alerts are dark red, which a color panel shows in red and a black-and-white panel shows in black. Alert levels are also spelled out and shown by their borders, so they don't depend on color.
- It has no scanlines, glow, or animation, and no night dimming, since paper has no light to dim.
- It fits the whole dashboard on the screen without scrolling, down to 800 × 480 panels. On short screens each alert gets one line (its title and end time).
- Every change on the screen makes an ePaper panel redraw, which on many panels is a visible flash. To avoid extra redraws, don't put `{time}` in `OUTPOST_SUBTITLE` (it changes every minute). You can also set `OUTPOST_THEME_SWITCHER=false` if nobody will change the theme from that screen.
- Color ePaper also works with the other themes and [reduced effects](#reduced-effects), but their dark backgrounds and dim colors look muddy on most panels.

This needs a web browser on the device, such as an ePaper tablet. Panels that only download a picture to show (many microcontroller and e-reader setups) aren't supported.

## Day/night dimming

Outpost can dim itself at night so a wall-mounted display isn't glaring in a dark room. It is on by default.

- **`sun` mode (default):** brightness follows the sun's position at your latitude and longitude. The display fades down over about 30 minutes after sunset and back up around sunrise. No internet connection or weather service is needed for this.
- **`schedule` mode:** dims between `OUTPOST_DIM_START` and `OUTPOST_DIM_END` with a 30-minute fade. Times use the clock of the device showing the dashboard, so make sure its time zone is correct.
- **Preview:** add `?dim=night`, `?dim=day`, or `?dim=0.5` to the address to try a brightness without waiting for dark.

Dimming is done in the browser, so it doesn't change your display's backlight. It also helps reduce burn-in on OLED screens.
