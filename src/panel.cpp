#include "panel.h"

#include <Arduino.h>
#include <Wire.h>
#include <esp_lcd_panel_ops.h>
#include <esp_lcd_panel_rgb.h>

// Pins and timings are from Waveshare's 4.3B config in ESP32_Display_Panel.

// CH422G I/O expander: each "register" is its own I2C address.
constexpr int I2C_SDA = 8, I2C_SCL = 9;
constexpr uint8_t CH422G_MODE = 0x24, CH422G_OUTPUT = 0x38;
constexpr uint8_t TOUCH_RST = 1 << 1, BACKLIGHT = 1 << 2, LCD_RST = 1 << 3, SD_CS = 1 << 4;

static uint8_t expanderPins = TOUCH_RST | SD_CS;
static esp_lcd_panel_handle_t panel;
static uint16_t *buffers[2];
static int back = 1;
static volatile uint32_t vsyncs = 0;
static uint32_t shownAt = 0;

static void expanderWrite(uint8_t address, uint8_t value) {
  Wire.beginTransmission(address);
  Wire.write(value);
  if (Wire.endTransmission() != 0) Serial.printf("CH422G write to 0x%02X failed\n", address);
}

static bool IRAM_ATTR onVsync(esp_lcd_panel_handle_t, const esp_lcd_rgb_panel_event_data_t *, void *) {
  vsyncs = vsyncs + 1;
  return false;
}

void panelBacklight(bool on) {
  expanderPins = on ? expanderPins | BACKLIGHT : expanderPins & ~BACKLIGHT;
  expanderWrite(CH422G_OUTPUT, expanderPins);
}

void panelInit() {
  Wire.begin(I2C_SDA, I2C_SCL, 400000);
  expanderWrite(CH422G_OUTPUT, expanderPins);  // LCD in reset, backlight off
  expanderWrite(CH422G_MODE, 0x01);            // IO0-7 are outputs
  delay(10);
  expanderPins |= LCD_RST;
  expanderWrite(CH422G_OUTPUT, expanderPins);
  delay(100);

  esp_lcd_rgb_panel_config_t cfg = {};
  cfg.clk_src = LCD_CLK_SRC_DEFAULT;
  cfg.timings.pclk_hz = 16 * 1000 * 1000;
  cfg.timings.h_res = PANEL_W;
  cfg.timings.v_res = PANEL_H;
  cfg.timings.hsync_pulse_width = 4;
  cfg.timings.hsync_back_porch = 8;
  cfg.timings.hsync_front_porch = 8;
  cfg.timings.vsync_pulse_width = 4;
  cfg.timings.vsync_back_porch = 8;
  cfg.timings.vsync_front_porch = 8;
  cfg.timings.flags.pclk_active_neg = true;
  cfg.data_width = 16;
  cfg.bits_per_pixel = 16;
  cfg.num_fbs = 2;
  cfg.bounce_buffer_size_px = PANEL_W * 10;  // prevents the picture drifting sideways
  cfg.hsync_gpio_num = 46;
  cfg.vsync_gpio_num = 3;
  cfg.de_gpio_num = 5;
  cfg.pclk_gpio_num = 7;
  cfg.disp_gpio_num = -1;
  const int data[16] = {14, 38, 18, 17, 10,      // B0-B4
                        39, 0, 45, 48, 47, 21,   // G0-G5
                        1, 2, 42, 41, 40};       // R0-R4
  for (int i = 0; i < 16; i++) cfg.data_gpio_nums[i] = data[i];
  cfg.flags.fb_in_psram = true;

  ESP_ERROR_CHECK(esp_lcd_new_rgb_panel(&cfg, &panel));
  esp_lcd_rgb_panel_event_callbacks_t callbacks = {};
  callbacks.on_vsync = onVsync;
  ESP_ERROR_CHECK(esp_lcd_rgb_panel_register_event_callbacks(panel, &callbacks, nullptr));
  ESP_ERROR_CHECK(esp_lcd_panel_reset(panel));
  ESP_ERROR_CHECK(esp_lcd_panel_init(panel));
  ESP_ERROR_CHECK(esp_lcd_rgb_panel_get_frame_buffer(panel, 2, (void **)&buffers[0], (void **)&buffers[1]));
}

uint16_t *panelBackBuffer() {
  // A swap can miss the frame already being sent out, so the old buffer is only
  // guaranteed to be off screen after two vsyncs (~51 ms).
  while (vsyncs - shownAt < 2) delay(1);
  return buffers[back];
}

void panelShow() {
  // Passing a driver-owned buffer makes this a swap, not a copy.
  ESP_ERROR_CHECK(esp_lcd_panel_draw_bitmap(panel, 0, 0, PANEL_W, PANEL_H, buffers[back]));
  shownAt = vsyncs;
  back ^= 1;
}
