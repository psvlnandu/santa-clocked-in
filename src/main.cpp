// Pixel-art Christmas scene for the Waveshare ESP32-S3-Touch-LCD-4.3B.
#include <Arduino.h>

#include "panel.h"
#include "scene.h"

constexpr int SCALE = PANEL_W / SCENE_W;
static_assert(SCENE_W * SCALE == PANEL_W && SCENE_H * SCALE == PANEL_H, "scale must be exact");

static uint16_t canvas[SCENE_W * SCENE_H];  // 48 KB, fits in fast internal RAM

// What each of the two screen buffers currently holds (they start out black).
static uint16_t drawn[2][SCENE_W * SCENE_H];

// Screen memory is slow, so only write the pixels that changed in this buffer.
static void drawScaled(uint16_t *screen, uint16_t *old) {
  for (int y = 0; y < SCENE_H; y++) {
    for (int x = 0; x < SCENE_W; x++) {
      int i = y * SCENE_W + x;
      uint16_t color = canvas[i];
      if (color == old[i]) continue;
      old[i] = color;
      uint16_t *block = screen + (y * PANEL_W + x) * SCALE;
      for (int row = 0; row < SCALE; row++, block += PANEL_W) {
        for (int col = 0; col < SCALE; col++) block[col] = color;
      }
    }
  }
}

void setup() {
  Serial.begin(115200);
  if (!psramFound()) {
    while (true) {
      Serial.println("No PSRAM found: check memory_type in platformio.ini");
      delay(2000);
    }
  }
  panelInit();
  sceneInit(esp_random);
}

void loop() {
  static uint32_t tick = 0, busyUs = 0;
  static TickType_t wake = xTaskGetTickCount();

  uint16_t *screen = panelBackBuffer();
  uint32_t start = micros();
  sceneRender(canvas, tick);
  drawScaled(screen, drawn[tick % 2]);
  panelShow();
  busyUs += micros() - start;

  if (tick == 0) panelBacklight(true);  // only light up once there is a picture
  if (++tick % 125 == 0) {              // every 10 s
    Serial.printf("frame work: %lu ms of %d ms\n", (unsigned long)(busyUs / 125000), TICK_MS);
    busyUs = 0;
  }
  vTaskDelayUntil(&wake, pdMS_TO_TICKS(TICK_MS));
}
