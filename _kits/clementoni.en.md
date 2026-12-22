---
name: Clementoni RoboMaker / Evolution Robot / Cyber Robot
title: App for Clementoni RoboMaker, Evolution Robot and Cyber Robot: free, in the browser
description: Drive Clementoni robots (RoboMaker START, Evolution Robot, Cyber Robot) from Chrome over Bluetooth: joystick, blocks and picture tiles for kids, sounds, eyes and lights. No install.
h1: Clementoni robots in the browser
sim: robomaker
art: clementoni
status: beta
---
ZiBrick connects to Clementoni robots from Chrome over Bluetooth LE, without the official app.

## What works

- **RoboMaker START (19132):** two motors, eye lights.
- **Evolution Robot:** driving in four directions, 32 sounds, eyes.
- **Cyber Robot:** driving in four directions, 10 sounds, lights.
- Driving with a joystick, keyboard, gamepad or by tilting the phone; your own remote.
- Block programs and picture tiles run in the app.
- The Action button switches the eyes or lights.

Evolution Robot and Cyber Robot only drive straight or turn on the spot: their protocol has no smooth curves. The app doesn't read the RoboMaker START sensor yet.

## How to connect

1. Switch the robot on. Close the Clementoni app on other phones: the robot talks to one device only.
2. Turn Bluetooth on. No pairing in the settings is needed.
3. Open [zibrick.app](https://zibrick.app), pick your robot in the Clementoni group, press **Connect → Bluetooth LE** and choose it (RoboMaker START is called XSTROBOT).

## Browsers

- **Android:** Chrome.
- **Computer:** Chrome or Edge.
- **iPhone / iPad:** the free Bluefy browser.

## Questions

### Which Clementoni robots work?

RoboMaker START (19132), Evolution Robot and Cyber Robot. The protocols of other Clementoni robots haven't been worked out.

### Do I need to change anything on the robot?

No, it runs on its own firmware.

### What does "beta" mean?

Clementoni doesn't publish its protocols: the drivers follow other people's readings of the official apps' traffic, and few people have tried them on real robots. If something doesn't work, the packet log from the Brick tab helps fix it.
