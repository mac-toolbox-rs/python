"""cffi on Mac OS 9, in its ABI mode: the program's C library, callbacks, structures."""
from cffi import FFI
ffi = FFI()
ffi.cdef("""size_t strlen(const char *); int snprintf(char *, size_t, const char *, ...); double pow(double, double);
  void qsort(void *, size_t, size_t, int (*)(const void *, const void *)); typedef struct { int quot, rem; } div_t; div_t div(int, int);
  struct s { int a; double d; }; struct t { double d; int a; }; struct bits { unsigned a : 3, b : 7, c : 22; };""")
C = ffi.dlopen(None)
print("strlen", C.strlen(b"Macintosh"), "pow", C.pow(2, 0.5))
b = ffi.new("char[]", 80); C.snprintf(b, 80, b"%d %.3f %s %lld", ffi.cast("int", 42), ffi.cast("double", 2.5), ffi.new("char[]", b"text"), ffi.cast("long long", 1 << 40)); print(ffi.string(b))
a = ffi.new("int[]", [5, 3, 9, 1, 7, 2, 8, 0, 6, 4])
@ffi.callback("int(const void *, const void *)")
def cmp(x, y): return ffi.cast("int *", x)[0] - ffi.cast("int *", y)[0]
C.qsort(a, len(a), 4, cmp); print(list(a))
r = C.div(17, 5); print("div", r.quot, r.rem)
print("sizes", ffi.sizeof("struct s"), ffi.offsetof("struct s", "d"), ffi.sizeof("struct t"))
x = ffi.new("struct bits *", (5, 100, 1000)); print("bits", bytes(ffi.buffer(x)).hex())
