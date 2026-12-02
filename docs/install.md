# Installing and running

The [README](../README.md#quick-start) has the quick start with Docker Compose. This page covers the other ways to run Outpost and where it keeps its data.

## Run the published image

To skip building, replace the `build:` section of your compose file with the image:

```yaml
services:
  outpost:
    image: ghcr.io/maxtrax04/outpost:latest
    container_name: outpost
    ports:
      - "8088:80"
    env_file:
      - .env
    volumes:
      - ./data:/data
    restart: unless-stopped
```

Or with plain Docker:

```
docker run -d --name outpost -p 8088:80 --env-file .env -v ./data:/data ghcr.io/maxtrax04/outpost:latest
```

Images are built for amd64 (PCs, unRAID) and arm64 (Raspberry Pi). Use a version tag such as `2026.12.0` to stay on a specific release, `2026.12` for that release's fixes,, or `edge` to try the latest changes from `main`.

## Data and storage

The updater writes normalized weather data to `/data/weather.json` inside the container, and the web server serves it to the dashboard. Mount `/data` as a volume (Compose does this with `./data`) so data survives restarts.

You can read the same file from other tools:

```bash
curl http://localhost:8088/data/weather.json
```

Every field is described in [docs/data-format.md](data-format.md), with a [JSON Schema](schema/weather-v1.json). The file has a `schema_version`, which goes up only when a change would break a tool that reads it.

## Running on unRAID

Outpost is in Community Apps:

1. In the **Apps** tab, search for **Outpost** and choose **Install**.
2. Set your location name, latitude, and longitude, and apply. The dashboard is at `http://<server>:8088`.

The template, [unraid/outpost.xml](../unraid/outpost.xml), has the port, the `/data` folder, and every
setting in [Settings](settings.md). The most used settings are shown; the rest are under "Show more
settings", API keys and passwords are hidden as you type them, and settings with fixed choices are
lists. The weather starts from Open-Meteo, which needs no key. unRAID sets `TZ` itself.

Without Community Apps, save [unraid/outpost.xml](https://raw.githubusercontent.com/maxtrax04/outpost/main/unraid/outpost.xml)
on the server as `/boot/config/plugins/dockerMan/templates-user/my-outpost.xml` (for example
`wget -O /boot/config/plugins/dockerMan/templates-user/my-outpost.xml <that address>` in the terminal),
then in the **Docker** tab choose **Add Container** and pick **Outpost** under **User templates**.

The template maps:

- **Port:** container `80` to host port `8088` (change it if that port is taken)
- **Path:** container `/data` to `/mnt/user/appdata/outpost`
- **Path (optional, your own themes):** container `/config/themes` to `/mnt/user/appdata/outpost/themes`, read only. Put each theme in its own folder there, for example `/mnt/user/appdata/outpost/themes/sonar/theme.css`, then restart the container. See [docs/themes.md](themes.md#adding-themes-without-rebuilding).

unRAID passes every setting in a template, including the ones left empty, and an empty setting means its
default, as if it weren't set (the same holds for lines such as `OUTPOST_CONTACT=` in a Compose `.env`).
