#include <stdint.h>
#include <stdio.h>

uint32_t fnv1a_hash(const uint8_t *data, size_t len) {
    uint32_t hash = 2166136261u;
    for (size_t i = 0; i < len; ++i) {
        hash ^= data[i];
        hash *= 16777619u;
    }
    return hash;
}

int main(void) {
    const char *sample = "malbolge-triage";
    printf("FNV1A=%08x\n", fnv1a_hash((const uint8_t *)sample, 15));
    return 0;
}
