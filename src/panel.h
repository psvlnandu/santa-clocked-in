// 800x480 RGB panel on the Waveshare ESP32-S3-Touch-LCD-4.3B.
#pragma once
#include <stdint.h>

constexpr int PANEL_W = 800;
constexpr int PANEL_H = 480;

void panelInit();                 // leaves the backlight off
void panelBacklight(bool on);
uint16_t *panelBackBuffer();      // waits until the hidden buffer is safe to draw on
void panelShow();                 // shows the buffer returned by panelBackBuffer()
