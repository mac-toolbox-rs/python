from cffi import FFI
ffi = FFI()
ffi.cdef('''
struct point { double x; int n; ...; };
double total(struct point *, int); struct point twice(struct point);
long each(int, long (*)(long, void *), void *);
extern "Python" long back(long, void *);
#define LIMIT ...
extern int counter;
''')
ffi.set_source("_ffipkg", '''
struct point { double x; char hidden; int n; };
#define LIMIT 0x12345678
int counter = 7;
static double total(struct point *p, int n) { double t = 0; while (n--) t += p->x * p->n, p++; return t; }
static struct point twice(struct point p) { p.x *= 2; p.n *= 2; counter++; return p; }
static long each(int n, long (*f)(long, void *), void *u) { long t = 0; for (int i = 0; i < n; i++) t += f(i, u); return t; }
''')
