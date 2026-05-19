# rocketleague-music

> **Old project** — built for fun, may use outdated library versions.

A tool that maps musical instrument notes to Rocket League keyboard inputs in real time. Play a recorder (or any audio input) and your Rocket League car moves to the music.

This was used to create a [YouTube video](https://www.youtube.com/watch?v=7YyG3ZAnUL4) where a recorder controlled a Rocket League car.

## How it works

The app captures audio from your microphone, detects the dominant note using FFT, then maps it to a keyboard key via [AutoHotKey](https://www.autohotkey.com/). A simple Tkinter GUI lets you start/stop listening.

Default note → key mappings:

| Note | Keys |
|------|------|
| B5   | W (forward) |
| A5   | W + A (forward-left) |
| G5   | W + D (forward-right) |
| F5   | S (reverse) |
| D5   | J |
| E5   | L |
| D6   | K |

## Setup

1. Install [AutoHotKey](https://www.autohotkey.com/)
2. Install dependencies:
   ```
   pip install pyaudio numpy ahk
   ```
3. Run `python main.py`
4. Click **Start listening**, then play your instrument with Rocket League in focus.
