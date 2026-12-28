/* A few functions that the tools in this folder's neighbours want and the SDK's C library lacks: gnulib looks into a
 * FILE through those of <stdio_ext.h>, and make asks confstr for the PATH to use when there is none. */
#include "stdio_ext.h"
#include <errno.h>
#include <stdio-bufio.h>
#include <string.h>
#include <sys/times.h>
#include <time.h>
#include <unistd.h>

static struct __file_bufio *buffered(FILE *f) { return f->flags & __SBUF ? (struct __file_bufio *)f : NULL; }

size_t __fpending(FILE *f) {
  struct __file_bufio *b = buffered(f);
  return b && b->dir == __SWR ? b->len : 0;
}

void __fpurge(FILE *f) {
  struct __file_bufio *b = buffered(f);
  if (b) b->len = b->off = 0;
  f->unget = 0;
}

int __freading(FILE *f) {
  struct __file_bufio *b = buffered(f);
  return !(f->flags & __SWR) || (b && b->dir == __SRD);
}

int __fwriting(FILE *f) {
  struct __file_bufio *b = buffered(f);
  return !(f->flags & __SRD) || (b && b->dir == __SWR);
}

void __fseterr(FILE *f) { f->flags |= __SERR; }

size_t confstr(int name, char *out, size_t size) {
  static const char path[] = "/usr/bin";
  if (name != _CS_PATH) { errno = EINVAL; return 0; }
  if (size) { strncpy(out, path, size - 1); out[size - 1] = 0; }
  return sizeof path;
}

/* The program's name: that of its file, as Mac OS has it (CurApName). */
const char *getprogname(void) {
  static char name[32];
  const unsigned char *p = (const unsigned char *)0x910;
  memcpy(name, p + 1, *p & 31);
  name[*p & 31] = 0;
  return name;
}

/* Mac OS counts no processor time: clock() gets the time that has passed. */
clock_t times(struct tms *t) {
  clock_t c = (unsigned long long)*(volatile unsigned *)0x16A * CLOCKS_PER_SEC / 60;      /* Ticks */
  if (t) *t = (struct tms){.tms_utime = c};
  return c;
}

/* Declared by the SDK's headers, and not in its library. mimalloc gives advice about memory that Mac OS 9 has no use for;
 * the others set the scheduling of a new program, which is not possible here. */
#include <sched.h>
#include <spawn.h>
#include <sys/mman.h>
int madvise(void *p, size_t n, int advice) { return 0; }
int posix_spawnattr_setschedpolicy(posix_spawnattr_t *a, int policy) { return ENOSYS; }
int posix_spawnattr_setschedparam(posix_spawnattr_t *a, const struct sched_param *p) { return ENOSYS; }
