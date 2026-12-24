// Host-only substitutes for the Arduino functions used by T73-S2-BENCH-1.
#pragma once
#include <stdint.h>
#include <string.h>
#include <assert.h>

constexpr int OUTPUT = 1, LOW = 0;
static uint32_t nowMs, duty, blockedMs;
static const char *input;
static unsigned reads;
static bool delayedWhileActive;
uint32_t millis() { return nowMs; }
void delay(unsigned ms) { nowMs += ms; }
void pinMode(int, int) {}
void digitalWrite(int pin, int level) { assert(pin == 6 && level == LOW); }
void ledcSetup(int, int hz, int bits) { assert(hz == 50 && bits == 16); }
void ledcAttachPin(int pin, int) { assert(pin == 6); }
void ledcDetachPin(int pin) { assert(pin == 6); }
void ledcWrite(int, uint32_t value) { duty = value; }
struct MockSerial {
    void begin(int) {}
    int available() { return *input != 0; }
    int read() { ++reads; return *input++; }
    void println(const char*) {}
    void printf(const char*, ...) {
        if (duty && blockedMs) {
            nowMs += blockedMs;
            delayedWhileActive = duty && blockedMs > 300;
        }
    }
} Serial;
