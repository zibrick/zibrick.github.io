---
name: LEGO® MINDSTORMS® NXT
title: LEGO MINDSTORMS NXT app for Android, Windows, Mac: free, in the browser
description: Drive and program a LEGO MINDSTORMS NXT (8527, 8547, 9797) from Chrome on Android or a computer, over Bluetooth or USB. Blocks, sensors, sound, files. Free, no install.
h1: LEGO MINDSTORMS NXT app in the browser
sim: nxt
art: nxt
status: ok
tested: NXT Education (9797): Bluetooth and USB, motors and the set’s sensors | Firmware update from the app (Linux, USB)
---
LEGO no longer updates the NXT software, and the NXT apps for phones are gone from the stores. ZiBrick opens in Chrome and connects to the NXT brick with the stock LEGO firmware.

## What works

- Driving with an on-screen joystick, keyboard, gamepad or by tilting the phone.
- Block programs (Scratch-like) and picture tiles for children who can't read yet. Programs run in the browser and highlight the current block.
- All NXT sensors: touch, light, sound, ultrasonic, color (NXT 2.0), plus charts and CSV export.
- Motors with rotation sensors: turn by degrees, drive a set distance.
- Sound: tones, piano, melodies, sound files on the brick.
- You can save a block program to the NXT and start it from the brick itself, without a phone (beta).
- Files and programs on the brick, messages between the brick and the phone.
- leJOS firmware via the MINDdroid connector.

## How to connect

1. On the NXT: *Bluetooth → On/Off → On*, *Visibility → Visible*.
2. Pair the NXT in the system Bluetooth settings (PIN `1234`, confirm with the orange button).
3. Open [zibrick.app](https://zibrick.app), choose NXT, press **Connect → Bluetooth / serial port** and pick the brick.

A USB cable works from a computer (Windows needs the WinUSB driver instead of LEGO Fantom, Linux a udev rule; the app shows how).

## Browsers

- **Android:** Chrome 137 or newer, over Bluetooth.
- **Computer:** Chrome or Edge on Windows, macOS, Linux, ChromeOS.
- **iPhone / iPad:** iOS can't reach the NXT (classic Bluetooth). The simulator works.

## FAQ

### Do I need to change the NXT firmware?

No. The stock LEGO firmware works. leJOS works too.

### Does it work with the NXT 2.0 (8547) and the Education set (9797)?

Yes, it's the same brick. ZiBrick supports the NXT 2.0 color sensor.

### Can the robot run without the phone?

Yes: "Save to the brick" on the Programs tab uploads the program to the NXT. Start it on the brick: My Files → Software files → program name → Run.

### Can I try it without the robot?

Yes: the simulator drives a virtual NXT robot with the same programs.
