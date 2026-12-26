// Tries hold.sh on something that fills memory as the trainer does: 4 threads touch pages at random, most of them zeros and mostly in a warm part, and what is in use
// grows to END_GB in SECONDS. It checks that every page comes back as it was. `gcc -O2 -pthread hold_try.c -o fill`, then `./fill END_GB SECONDS WARM_GB` in a
// memory group of its own with compressed swap. 800 MB of limit, `./fill 1.5 40 0.6`: killed after 4 seconds without hold.sh, through to the end with it.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <pthread.h>
#include <sys/mman.h>
#include <time.h>
static char *m; static volatile uint64_t used; static uint64_t end; static double secs, warm; static struct timespec t0; static volatile uint64_t touched[4];
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec - t0.tv_sec + 1e-9 * (t.tv_nsec - t0.tv_nsec); }
static void *work(void *a) {
  long id = (long)a; uint64_t x = 88172645463325252ull + 977 * id, n = 0;
  while (1) {
    x ^= x << 13; x ^= x >> 7; x ^= x << 17;
    if ((n++ & 1023) == 0) { double t = now(); if (t > secs) return 0; if (id == 0) used = (uint64_t)(end * (0.6 + 0.4 * t / secs)) & ~4095ull; touched[id] = n; }
    uint64_t span = (x >> 60) ? (uint64_t)(warm * 1e9) : used;     // 15 of 16 in the warm part
    if (span > used) span = used;
    uint64_t p = ((x >> 8) % (span / 4096)) * 4096;
    // the check: a page's first word is its own number once it was written
    uint64_t *w = (uint64_t *)(m + p); if (w[0] && w[0] != p + 1) { fprintf(stderr, "WRONG page\n"); exit(3); }
    w[0] = p + 1; ((float *)(m + p))[2 + (x >> 20) % 1000] += 1.0f;
  }
}
int main(int c, char **v) {
  end = (uint64_t)(atof(v[1]) * 1e9); secs = atof(v[2]); warm = atof(v[3]); clock_gettime(CLOCK_MONOTONIC, &t0); used = end * 6 / 10;
  m = mmap(0, end + 4096, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0);
  pthread_t t[4]; for (long i = 0; i < 4; i++) pthread_create(&t[i], 0, work, (void *)i);
  for (int i = 0; i < 4; i++) pthread_join(t[i], 0);
  printf("whole, %.0f million touches in %.0f s\n", (touched[0] + touched[1] + touched[2] + touched[3]) / 1e6, now());
}
