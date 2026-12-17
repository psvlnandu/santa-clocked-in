// The animated scene at 200x120. No hardware code, so it also builds on a PC.
#pragma once
#include <stdint.h>

constexpr int SCENE_W = 200;
constexpr int SCENE_H = 120;
constexpr int TICK_MS = 80;  // 12.5 fps; all speeds in scene.cpp are in ticks

void sceneInit(uint32_t (*randomSource)());
void sceneRender(uint16_t *canvas, uint32_t tick);  // call once per tick
