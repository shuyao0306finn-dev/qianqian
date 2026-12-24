// Compile against the unmodified T73 source. No device or USB access.
#include "main.cpp"
#include <stdio.h>

static void feed(const char *bytes) {
    input = bytes;
    reads = 0;
    loop();
}

int main() {
    setup();
    feed("ARM\nP1500\n");
    assert(duty == 4915);
    nowMs = 299;
    feed("");
    assert(duty);
    feed("");
    assert(!duty);
    feed("ARM\nP1450\nSTOP\n");
    assert(!duty && !bench.armed);
    char flood[4097];
    memset(flood, 'x', 4096);
    flood[4096] = 0;
    feed(flood);
    printf("reads per loop = %u\n", reads);
    feed("\nARM\n");
    blockedMs = 450;
    feed("P1550\n");
    printf("simulated blocked write = %u ms, PWM still set = %d\n", blockedMs, delayedWhileActive);
    assert(delayedWhileActive && duty);
    feed("");
    assert(!duty);
    puts("nominal boundary and STOP passed; blocked output counterexample reproduced");
}
