---
name: cinematic-street
description: Build one old street at night in Blender with a light set-up and one slow camera move, then change it by request. Use when the user asks for a street, a night scene or a first 3D clip.
---

# Cinematic Street (free starter by Kairo Renders)

`street.py` in this folder builds and renders one street with Blender, by code. Nothing has to be downloaded for it.

## Do this
1. **Find Blender** (4.2 or newer). Windows: `C:\Program Files\Blender Foundation\Blender *\blender.exe`. Mac: `/Applications/Blender.app/Contents/MacOS/Blender`. Linux: `blender`. If it is missing, ask the user to install it from blender.org and stop.
2. **One picture first.** Never start with a video.
   `"<blender>" -b --factory-startup -P "<this folder>/street.py" -- --out street.png`
3. **Show the picture**, then ask one short question: what should change?
4. **Change one thing at a time** with the options, or by editing `street.py`.
5. **Clip last**, only after the user likes the picture: run the same command with `--frames 48`. It saves 48 numbered pictures, then joins them into `street.mp4` by itself (2 seconds). It can be stopped and started again: finished pictures are kept. If any other option changed since the last clip, use a new `--out` name. Tell the user first that it can take from minutes to about an hour without a graphics card.

## Options
| Option | Meaning |
|---|---|
| `--seed 11` | a different street |
| `--width 9` | narrow or wide road |
| `--mist 2` | more mist, 0 for none |
| `--lens 35` | closer camera |
| `--grey` | shapes only, to check the layout |
| `--size 1920x1080 --samples 24` | final quality |

## Rules that make it look good
- One thing to look at. If something else is bright, turn it off.
- Cold blue light plus warm orange light. No third colour.
- Camera low, one slow move.
- Grey first, colour second, clip last.
- If the user says "make it scary" or "make it better", ask what should change, or offer three clear changes.
