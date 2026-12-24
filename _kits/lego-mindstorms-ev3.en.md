---
name: LEGO® MINDSTORMS® EV3
title: LEGO MINDSTORMS EV3 app for Android and PC: free, in the browser
description: Drive and program a LEGO MINDSTORMS EV3 (31313, 45544) from Chrome over Bluetooth or USB. Blocks, programs on the brick, sensors detected automatically, sound, files. A replacement for the retired EV3 apps.
h1: LEGO MINDSTORMS EV3 app in the browser
sim: ev3
art: ev3
status: beta
tested: EV3 brick: Bluetooth connection (Linux), motors
---
LEGO retired MINDSTORMS in 2022, and the EV3 apps no longer install on many new phones and computers. ZiBrick runs in Chrome and talks to the EV3 brick with the stock firmware.

## What works

- Driving with a joystick, keyboard, gamepad or phone tilt; cars and tanks.
- Block programs and picture tiles; a program runs in the browser, or you save it to the brick and it runs without a phone.
- Four motors with rotation sensors: turn by degrees, drive a set distance.
- The app detects sensors by itself: touch, color, ultrasonic, gyro, infrared. Charts and CSV.
- IR beacon: a remote for driving and blocks for heading / distance to the beacon and its buttons.
- Sound, files and programs on the brick, renaming the brick.

## How to connect

1. On the EV3 open the settings tab (the wrench) → Bluetooth: tick *Visibility* and *Bluetooth*, leave *iPhone/iPad/iPod* unticked.
2. Pair the EV3 in the system Bluetooth settings (PIN `1234`, confirm with the centre button).
3. Open [zibrick.app](https://zibrick.app), choose EV3, press **Connect → Bluetooth / serial port** and pick the brick.

From a computer the USB cable works too: plug it into the port marked PC.

## Browsers

- **Android:** Chrome 137 or newer, over Bluetooth.
- **Computer:** Chrome or Edge on Windows, macOS, Linux, ChromeOS (Bluetooth or USB).
- **iPhone / iPad:** iOS can't reach the EV3. The simulator works.

## FAQ

### Does it work with the Home (31313) and Education (45544) sets?

Yes, the brick is the same.

### Can the robot run without the phone?

Yes: "Save to the brick" on the Programs tab uploads the program to the EV3. Start it on the brick: File Navigation → Zibrick → program name.

### Can I drive with the IR beacon?

Yes. Turn on "IR beacon as a remote" on the Drive tab: red buttons drive the left side, blue the right side, the big button stops. The IR sensor can be on any port.

### Do I need ev3dev or another firmware?

No, the stock LEGO firmware.

### What does "beta" mean?

The driver follows LEGO's published communication protocol, but few real robots have tried it yet. If something doesn't work, the packet log from the Brick tab helps fix it.
