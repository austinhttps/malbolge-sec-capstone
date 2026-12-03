#include <stddef.h>
#include <stdint.h>

typedef struct {
    uint8_t buf[64];
    size_t head;
    size_t tail;
    size_t count;
} ring_buffer_t;

int rb_push(ring_buffer_t *rb, uint8_t byte) {
    if (rb->count >= 64) {
        return -1;
    }
    rb->buf[rb->head] = byte;
    rb->head = (rb->head + 1) % 64;
    rb->count++;
    return 0;
}

int rb_pop(ring_buffer_t *rb, uint8_t *out) {
    if (rb->count == 0) {
        return -1;
    }
    *out = rb->buf[rb->tail];
    rb->tail = (rb->tail + 1) % 64;
    rb->count--;
    return 0;
}
