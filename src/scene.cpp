#include "scene.h"

#include <string.h>

#include "assets.h"

// ---- Tweak me ---------------------------------------------------------------
constexpr int HEAD_TICKS = 6;    // ticks per head-bob frame (~2 fps)
constexpr int HANDS_TICKS = 1;   // ticks per typing frame   (~12 fps)
constexpr int STEAM_TICKS = 3;   // ticks per steam frame    (~4 fps)
constexpr int LIGHTS_TICKS = 3;  // ticks per light step
constexpr int TYPE_MIN_TICKS = 125;  // types for 10 s ...
constexpr int TYPE_MAX_TICKS = 315;  // ... to 25 s between breaks
constexpr int FLAKE_COUNT = 34;
constexpr float SNOW_DRIFT = 0.15f;  // px per tick, to the right

// ---- Constants matching the art ---------------------------------------------
constexpr int SNOW_X0 = 72, SNOW_X1 = 192, SNOW_Y0 = 8, SNOW_Y1 = 76;

constexpr uint16_t rgb(int r, int g, int b) {
  return (r >> 3) << 11 | (g >> 2) << 5 | b >> 3;
}
constexpr uint16_t SNOW_COLOR = rgb(244, 244, 244);
constexpr uint16_t LIGHT_YELLOW = rgb(255, 227, 138);
constexpr uint16_t LIGHT_PINK = rgb(255, 138, 154);
constexpr uint16_t LIGHT_OFF = rgb(110, 90, 70);

struct Point { uint8_t x, y; };
static const Point TREE_LIGHTS[] = {{24, 44}, {31, 43}, {44, 41}, {20, 66}, {30, 64}, {40, 62},
                                    {49, 61}, {16, 91}, {26, 89}, {37, 87}, {46, 86}, {54, 84}};

// ---- Breaks from typing: each step is held for a number of ticks -------------
constexpr int NO_ARM = -1;
struct Step {
  uint8_t ticks;
  const Sprite *head;
  uint8_t headFrame;
  int8_t armFrame;  // 0 reaching, 1 at the mug, 2 carrying it, 3 drinking
  bool mugOnDesk;
};

static const Step LOOK_AT_SNOW[] = {
    {4, &look_sprite, 0, NO_ARM, true},  // turn around
    {18, &look_sprite, 1, NO_ARM, true}, {14, &look_sprite, 2, NO_ARM, true},
    {18, &look_sprite, 1, NO_ARM, true}, {14, &look_sprite, 2, NO_ARM, true},
    {4, &look_sprite, 0, NO_ARM, true},  // turn back
};
static const Step SIP[] = {
    {3, &sip_sprite, 1, 0, true},    {4, &sip_sprite, 2, 1, true},  // reach
    {4, &sip_sprite, 1, 2, false},   {16, &sip_sprite, 0, 3, false},  // first sip
    {10, &head_sprite, 0, 2, false}, {14, &sip_sprite, 0, 3, false},  // second sip
    {4, &sip_sprite, 1, 2, false},   {4, &sip_sprite, 2, 1, true},  // put it back
    {3, &sip_sprite, 1, 0, true},
};

static const Step *step;  // nullptr while typing
static int stepsLeft, ticksLeft;
static bool sipNext;

struct Flake { float x, y, speed; bool wide; };
static Flake flakes[FLAKE_COUNT];
static uint32_t (*nextRandom)();

static float randomIn(float lo, float hi) {
  return lo + (hi - lo) * (nextRandom() % 10000) / 10000.0f;
}

static void startTyping() {
  step = nullptr;
  ticksLeft = randomIn(TYPE_MIN_TICKS, TYPE_MAX_TICKS);
}

template <int N>
static void startBreak(const Step (&steps)[N]) {
  step = steps;
  stepsLeft = N;
  ticksLeft = step->ticks;
}

// Typing, snow, typing, sip, typing, ...
static void advanceStory() {
  if (--ticksLeft > 0) return;
  if (!step) {
    sipNext ? startBreak(SIP) : startBreak(LOOK_AT_SNOW);
    sipNext = !sipNext;
  } else if (--stepsLeft > 0) {
    ticksLeft = (++step)->ticks;
  } else {
    startTyping();
  }
}

void sceneInit(uint32_t (*randomSource)()) {
  nextRandom = randomSource;
  sipNext = false;
  startTyping();
  for (Flake &f : flakes) {
    f.x = randomIn(SNOW_X0, SNOW_X1);
    f.y = randomIn(SNOW_Y0, SNOW_Y1);
    f.speed = randomIn(0.3f, 0.9f);
    f.wide = nextRandom() % 10 < 3;
  }
}

// The mask keeps snow on the glass, so it looks like it falls behind the frame.
static void snowPixel(uint16_t *canvas, int x, int y) {
  int i = y * SCENE_W + x;
  if (snow_mask[i >> 3] & (0x80 >> (i & 7))) canvas[i] = SNOW_COLOR;
}

static void drawSnow(uint16_t *canvas) {
  for (Flake &f : flakes) {
    f.y += f.speed;
    f.x += SNOW_DRIFT;
    if (f.y >= SNOW_Y1 + 1) {
      f.y = SNOW_Y0;
      f.x = randomIn(SNOW_X0, SNOW_X1);
    }
    if (f.x >= SNOW_X1 + 1) f.x = SNOW_X0;
    snowPixel(canvas, f.x, f.y);
    if (f.wide) snowPixel(canvas, (int)f.x + 1, f.y);
  }
}

static void drawLights(uint16_t *canvas, uint32_t tick) {
  uint32_t step = tick / LIGHTS_TICKS;
  int i = 0;
  auto draw = [&](int x, int y, bool tall) {
    bool on = (step + i) % 3 != 0;
    uint16_t color = i % 2 ? LIGHT_PINK : LIGHT_YELLOW;
    canvas[y * SCENE_W + x] = on ? color : LIGHT_OFF;
    if (on && tall) canvas[(y + 1) * SCENE_W + x] = color;
    i++;
  };
  for (int x = 70; x <= 194; x += 8) draw(x, 3 + i % 2, true);  // string lights
  for (const Point &p : TREE_LIGHTS) draw(p.x, p.y, false);
}

static uint16_t blend(uint16_t bg, uint16_t fg, int a) {
  auto mix = [a](int b, int f) { return (f * a + b * (255 - a) + 127) / 255; };
  return mix(bg >> 11, fg >> 11) << 11 | mix(bg >> 5 & 63, fg >> 5 & 63) << 5 |
         mix(bg & 31, fg & 31);
}

static void drawSprite(uint16_t *canvas, const Sprite &s, int frame) {
  int i = frame * s.w * s.h;
  for (int y = 0; y < s.h; y++) {
    uint16_t *dst = canvas + (s.y + y) * SCENE_W + s.x;
    for (int x = 0; x < s.w; x++, i++) {
      if (s.pixels[i] == TRANSPARENT_KEY) continue;
      dst[x] = s.alpha ? blend(dst[x], s.pixels[i], s.alpha[i]) : s.pixels[i];
    }
  }
}

void sceneRender(uint16_t *canvas, uint32_t tick) {
  memcpy(canvas, bg_pixels, sizeof(bg_pixels));
  drawSnow(canvas);
  drawLights(canvas, tick);
  if (!step || step->mugOnDesk) {
    drawSprite(canvas, mug_sprite, 0);
    drawSprite(canvas, steam_sprite, tick / STEAM_TICKS % 4);
  }
  if (!step) {
    drawSprite(canvas, head_sprite, tick / HEAD_TICKS % 4);
    drawSprite(canvas, hands_sprite, tick / HANDS_TICKS % 4);
  } else {
    drawSprite(canvas, *step->head, step->headFrame);
    if (step->armFrame == NO_ARM) {
      drawSprite(canvas, hands_sprite, 2);  // both hands resting
    } else {
      drawSprite(canvas, arm_sprite, step->armFrame);  // includes the other hand
    }
  }
  advanceStory();
}
