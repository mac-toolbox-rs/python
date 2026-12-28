"""What cffi's modules with compiled C code need; run it: python3 -m ffipkg"""
from _ffipkg import ffi, lib
@ffi.def_extern()
def back(n, u): return n * ffi.from_handle(u)
def check():
    p = ffi.new("struct point[]", 3)
    for i in range(3): p[i].x, p[i].n = i + .5, i + 1
    h = ffi.new_handle(10); q = lib.twice(p[2])
    return ffi.sizeof("struct point"), lib.total(p, 3), (q.x, q.n), lib.each(5, lib.back, h), hex(lib.LIMIT), lib.counter
if __name__ == "__main__":
    got = check(); print(got); assert got == (16, 11.0, (5.0, 6), 100, "0x12345678", 8)
