---
name: LEGO® SPIKE™ Prime / Essential / Robot Inventor
title: LEGO SPIKE Prime, Essential and Robot Inventor app in the browser, free
description: Program a LEGO SPIKE Prime (45678), SPIKE Essential (45345) or Robot Inventor (51515) hub with blocks from Chrome, see sensors live. SPIKE Essential drives live with a joystick. Opens LEGO .llsp3 files.
h1: LEGO SPIKE and Robot Inventor in the browser
sim: spike
art: spike
status: beta
tested: Robot Inventor hub with Pybricks 4.1.3: connection, medium motor, force sensor
---
ZiBrick connects to the SPIKE hub over Bluetooth with the stock LEGO firmware. Robot Inventor (51515) uses the same hub. The app turns block programs into MicroPython and runs them on the Prime hub. The SPIKE Essential hub speaks another LEGO protocol (Powered Up) and drives live, like the Technic Hub.

## What works

- Block programs and picture tiles: on the Prime hub they run on the hub itself, with SPIKE Essential in the app.
- SPIKE Essential: live driving with a joystick, keyboard or gamepad, the motors tab, holding the heading with the hub's gyro.
- Sensors and battery live: color, distance, force, the hub's tilt.
- Programs from the LEGO apps (`.llsp3`, `.llsp`, `.lms`) open and convert into ZiBrick blocks; export back to `.llsp3`.
- SPIKE Prime with the free Pybricks firmware: live driving with a joystick, keyboard or gamepad, like other kits.

## How to connect

1. Switch the hub on with the centre button, then press the Bluetooth button: the light blinks.
2. Turn on Bluetooth. No pairing in the system settings.
3. Open [zibrick.app](https://zibrick.app), choose SPIKE Prime / Robot Inventor or SPIKE Essential, press **Connect → Bluetooth LE** and pick the hub.

## Browsers

- **Android:** Chrome.
- **Computer:** Chrome or Edge.
- **iPhone / iPad:** the free Bluefy browser.

## FAQ

### Why no joystick on SPIKE Prime with the stock firmware?

The LEGO protocol for the Prime hub has no live motor commands, only programs. Install Pybricks (code.pybricks.com) to drive it live.

### Do my SPIKE App projects open?

Word-block projects open with **Open** on the Programs tab. ZiBrick marks blocks without a counterpart; Python projects don't convert yet.
