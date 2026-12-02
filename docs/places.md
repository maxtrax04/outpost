# Other places

Besides home, a screen can show the weather somewhere else. Open the panel with the button in the bottom-left corner, type a place name under LOCATION, and pick a result. Searches go to [Open-Meteo's geocoding service](https://open-meteo.com/en/docs/geocoding-api) (through Outpost, which keeps each search for a day and sends at most one a second). The chosen place and the places chosen before are kept in that browser only, never on the server. Choose Home to go back, or `x` to forget a place.

To pin one screen to a place, add it to the address: `http://outpost.local:8088/?lat=41.5&lon=-101.25&name=Cinder%20Flats`. That screen then shows that place whatever is chosen in the panel.

Outpost fetches the weather for that screen through its own API (`/api/weather?lat=..&lon=..&name=..`), so the screen still talks only to Outpost. The night dimming, sunrise, and sunset follow the place shown. Because anyone who can open the dashboard can ask for other places, Outpost limits what that costs:

- Coordinates are rounded to 2 decimals (about 1 km), so nearby screens share one fetch.
- A place is fetched only while a screen shows it, and at most every 15 minutes (or `OUTPOST_UPDATE_INTERVAL`, if longer). A place nobody has looked at for an hour is forgotten. Other places are kept only in memory: not in `weather.json`, on disk, or in the log.
- `OUTPOST_LOCATION_LIMIT` (30 by default) caps the weather fetches an hour for all other places together. When it is used up, a place already shown gets its last data again, and a new one is refused until the hour has passed. Home is never limited.
- With a Pirate Weather key, other places use it only while Pirate Weather reports calls to spare after what home needs until the monthly reset, plus 10%. Otherwise they use Open-Meteo (and, outside the US and Norway, have no alerts). `OUTPOST_LOCATION_PIRATEWEATHER=false` keeps the key for home.
- The web server allows each address 5 API requests a second.

`OUTPOST_LOCATION_SEARCH=false` turns other places off: the search leaves the panel, and pinned addresses are refused too, since anyone can edit an address. `OUTPOST_THEME_SWITCHER=false` removes the panel, search included, from every screen. If Outpost can be reached from the internet, turn it off or put Outpost behind a reverse proxy with a login.

## My location

On a phone or laptop, **Use my location** in the panel asks the browser where the device is, once, and shows the weather there as "My location". It is saved with the other places; tap the button again to update it, since Outpost does not follow the device around. If the browser refuses (permission denied, no position found, or it took too long), the panel says why and the search still works.

Browsers share a location only with HTTPS pages (and `http://localhost`), so on a plain `http://outpost.local:8088` address the button says "(needs HTTPS)". To use it, put Outpost behind a reverse proxy with a certificate. Outpost needs nothing special for this: its paths are relative and the API is under `/api/`. Some ways:

- **Caddy**, which gets a certificate on its own:

  ```
  outpost.example.com {
      reverse_proxy 192.168.1.20:8088
  }
  ```

  For a name that only exists on your home network, use Caddy's DNS challenge, or `tls internal` (then each device has to trust Caddy's local certificate authority).
- **Tailscale**: `tailscale serve --bg 8088` on the machine running Outpost gives it an `https://<machine>.<tailnet>.ts.net` address for the devices on your tailnet.
- **A proxy you already run** (Nginx Proxy Manager, Traefik, SWAG on unRAID): add a host that points to port 8088, with a certificate.

Inside another page's frame, such as Home Assistant's Webpage card, browsers don't share a location; search for the place instead.

Privacy: the browser may ask your device's location service to work out the position. Outpost rounds it to 2 decimals (about 1 km) in the browser before it is stored or sent anywhere. From there it is treated like any searched place: kept in that browser, sent to Outpost and on to the weather services, and never logged or written to disk on the server.
