# Holiday cubicle display — handoff for Claude Code

## Goal
Animated pixel-art Christmas scene on a **Waveshare ESP32-S3 Touch LCD 4.3B** (800×480 RGB panel, 8 MB PSRAM), hung near my cubicle.
Scene: girl in red sweater + Santa hat typing on a laptop at a desk, window with snow falling outside, Christmas tree with baubles and blinking lights, steam from a red mug, head bob, typing fingers.

## Decisions so far
- Board: ESP32-S3 Touch LCD 4.3B (not the 2.8" TFT shield or Nextion).
- Style: pixel art at **200×120**, scaled **4×** (nearest-neighbor) to 800×480.
- Approach: layered sprites + code-drawn effects (NOT a single looping GIF).
- Art editor: Pixelorama.

## Art assets (holiday_scene_layers.zip)
All PNGs are 200×120 RGBA (sprite sheets are 800×120 = 4 frames side by side).
| File | Purpose |
|---|---|
| 01_wall.png … 06_desk_laptop_mug.png | Static layers (bottom → top). Note order: 05_girl_body is under 06_desk so the desk front covers her lap. |
| background_flat.png | All static layers merged — what the ESP32 draws as the base. |
| 07_girl_head_sheet_4frames.png | Head bob, frame offsets (0,0),(1,0),(1,1),(1,0). Play slow (~2 fps step). |
| 08_girl_hands_sheet_4frames.png | Typing hands, alternating fingers. Play fast (~12 fps). |
| 09_steam_sheet_4frames.png | Mug steam rising/fading (~4–6 fps). |
| make_scene.py | Pillow script that generated everything; source of light/snow constants. |

## Drawn in code (not in the art)
- **Snow**: ~34 flakes inside the window, x 72–192, y 8–76 (200×120 coords). Skip the mullions (x 130–134, y 40–44). Fall 0.3–0.9 px/frame, slight drift right, respawn at top. ~30% are 2 px wide. Snow must render *between* window_outside and window_frame — simplest: keep a copy of the background, and when moving a flake, restore the pixel from the background then draw the new one only if that pixel was "sky/snow" (or keep a 200×120 mask of the window glass).
- **Lights**: string lights at y 3–4 every 8 px from x 70–194; tree lights at
  (24,44) (31,43) (44,41) (20,66) (30,64) (40,62) (49,61) (16,91) (26,89) (37,87) (46,86) (54,84).
  Alternate warm yellow (255,227,138) / pink (255,138,154); off color (110,90,70); each cycles with a phase offset.

## Next stages
7. Converter script: PNG → RGB565 C arrays (header files), with a transparent key color (e.g. magenta 0xF81F) for sprites; crop sprite frames to their bounding boxes to save flash.
8. Firmware: init the 4.3B RGB panel (LovyanGFX or Arduino_GFX), draw background at 4×.
9. Firmware: 200×120 canvas in PSRAM → compose background + sprites + snow + lights each frame → scale 4× to panel. Target 12–15 fps.
10. Polish (timing, extra details), USB-C power, frame + hang at cubicle.

## Open question
PlatformIO or Arduino IDE for this board — confirm before scaffolding.
