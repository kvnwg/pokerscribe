/* A small container (16 GB) refuses the trainer's biggest array, 17 GB, although a short training
 * touches only a small part of it: Linux turns down any single request above the machine's memory.
 * This asks for such arrays without a reservation, for one program only and without touching the
 * machine's settings. It also turns off large pages, which would fill the memory with the zeros
 * around each number (`blueprint train` has no switch for them). For the free check; the rented machine has memory enough and never uses it.
 *   cc -shared -fPIC -O2 -o noreserve.so noreserve.c ;  LD_PRELOAD=./noreserve.so blueprint ... */
#define _GNU_SOURCE
#include <stddef.h>
#include <sys/mman.h>
#include <sys/syscall.h>
#include <unistd.h>

#define BIG ((size_t)1 << 30)
#define MOST 256

extern void *__libc_calloc(size_t, size_t);
extern void __libc_free(void *);

static struct { void *at; size_t bytes; } kept[MOST];
static volatile int lock;

static void take(void) { while (__sync_lock_test_and_set(&lock, 1)) { } }
static void give(void) { __sync_lock_release(&lock); }

void *calloc(size_t n, size_t each) {
    size_t bytes;
    if (__builtin_mul_overflow(n, each, &bytes) || bytes < BIG) return __libc_calloc(n, each);
    void *p = mmap(NULL, bytes, PROT_READ | PROT_WRITE,
                   MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0);
    if (p == MAP_FAILED) return NULL;
    take();
    for (int i = 0; i < MOST; i++)
        if (!kept[i].at) { kept[i].at = p; kept[i].bytes = bytes; give(); return p; }
    give();
    munmap(p, bytes);
    return NULL;
}

void free(void *p) {
    if (p && ((size_t)p & 4095) == 0) {
        take();
        for (int i = 0; i < MOST; i++)
            if (kept[i].at == p) {
                size_t bytes = kept[i].bytes;
                kept[i].at = NULL;
                give();
                munmap(p, bytes);
                return;
            }
        give();
    }
    __libc_free(p);
}

int madvise(void *p, size_t bytes, int advice) {
    if (advice == MADV_HUGEPAGE) return 0;
    return (int)syscall(SYS_madvise, p, bytes, advice);
}
