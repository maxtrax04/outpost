# Sensors

Outpost can show readings from [Home Assistant](https://www.home-assistant.io) beside the weather: indoor temperature, humidity, a door, the garage, anything Home Assistant has. List the entities in `OUTPOST_SENSORS`, separated by commas:

```bash
OUTPOST_SENSORS=sensor.living_room_temperature, sensor.living_room_humidity, Garage=binary_sensor.garage_door
OUTPOST_HA_URL=http://homeassistant.local:8123
OUTPOST_HA_TOKEN=your-long-lived-access-token
```

- **Names and units** come from Home Assistant. Put a label before `=` to show another name, and a unit in brackets after the entity to show another unit: `Attic=sensor.attic_temperature [°F]`. Outpost doesn't convert sensor readings (`OUTPOST_UNITS` is for the weather).
- **Numbers** under 100 show one decimal, larger ones none. Power over 1000 W shows in kW.
- **Doors, windows, and garage doors** read Open or Closed, motion and occupancy Detected or Clear, and other on/off sensors On or Off. Other text, like a lock's "locked", is shown as it is.
- **Missing readings** show `--`: an entity that is unavailable, or one that isn't in Home Assistant (the log says which). If Home Assistant can't be reached, the last readings stay for 15 minutes.
- **The token** is a long-lived access token from your Home Assistant profile (Security tab). It is only sent to Home Assistant, and never to a screen. In the [Home Assistant add-on](home-assistant.md), Outpost reads Home Assistant on its own: list the entities under **Sensors** in its options, and leave the URL and token out.

Outpost reads each entity every `OUTPOST_SENSORS_INTERVAL` seconds (10 by default), and screens ask Outpost every 15 seconds. It only reads the entities you list, and it never changes anything in Home Assistant.

Anyone who can open the dashboard sees these readings. If Outpost can be reached from the internet without a login in front of it, don't list doors, locks, or who is home.

## Power

The power panel shows your home's energy at a glance: what the home uses, what solar makes, what goes to or comes from the grid, and the battery's charge. Give each part you have one Home Assistant entity; leave out the ones you don't have:

```bash
OUTPOST_POWER_HOME=sensor.house_power
OUTPOST_POWER_SOLAR=sensor.solar_power
OUTPOST_POWER_GRID=sensor.grid_power
OUTPOST_POWER_BATTERY=sensor.battery_level
```

- **Home** and **Solar** show the power now, in W or kW (from 1000 W).
- **Grid** reads Importing or Exporting under the amount. Positive means importing, Home Assistant's usual way. If your meter counts exports as positive, set `OUTPOST_POWER_GRID_INVERT=true`.
- **Battery** shows the charge in percent, with a bar (a dial in Field Station).
- A label before `=` replaces the name, as for sensors: `Roof=sensor.solar_power`.

Power uses the same Home Assistant connection (`OUTPOST_HA_URL` and `OUTPOST_HA_TOKEN`, or nothing in the add-on) and is read with the sensors, every `OUTPOST_SENSORS_INTERVAL` seconds. Any of the parts can come from MQTT instead (see below). On a wide screen, power and sensors sit side by side; on a landscape tablet, power goes under the forecast.

## MQTT

Without Home Assistant, or for a device that only talks MQTT (a Tasmota plug, a Zigbee2MQTT sensor, an ESP board), Outpost can read topics straight from your MQTT broker. Write `mqtt:` and the topic wherever an entity goes, in `OUTPOST_SENSORS` or a power part:

```bash
OUTPOST_SENSORS=Shed=mqtt:shed/temperature [°C], Garage=mqtt:zigbee2mqtt/garage_door#contact
OUTPOST_POWER_HOME=mqtt:tele/house_meter/SENSOR#ENERGY.Power [W]
OUTPOST_MQTT_HOST=mqtt.local
OUTPOST_MQTT_USERNAME=outpost
OUTPOST_MQTT_PASSWORD=your-broker-password
```

- **The message** is a number or text (`21.5`, `ON`), or JSON with the field named after `#`: `mqtt:zigbee2mqtt/shed#temperature` reads `{"temperature": 21.5, ...}`. A dot goes into a field inside another (`#ENERGY.Power`), and a number into a list (`#values.0`).
- **Names and units:** MQTT has none, so give a label before `=` and a unit in brackets. Without a label the tile shows the field or the last part of the topic.
- **On and off:** `ON`, `OFF`, `true`, and `false` read On or Off (JSON `true` and `false` too). `1` and `0` stay numbers.
- **Exact topics only:** no `+` or `#` wildcards, so the broker sends only what is listed. Retained messages show at once; other topics show `--` until their first message.
- **Missing:** a reading stays while the broker is connected, however long ago it changed. If the broker can't be reached for 15 minutes, its readings show `--`. Outpost connects again on its own, waiting longer each time (up to 5 minutes).
- **In the add-on**, with the [Mosquitto broker add-on](https://github.com/home-assistant/addons/tree/master/mosquitto) installed, Outpost gets the broker and a login from Home Assistant: nothing to set. To use another broker, set **MQTT broker** and its login in the options.

Outpost only subscribes: it never publishes, and the password is never logged or sent to a screen. MQTT and Home Assistant readings can be mixed in one list.
