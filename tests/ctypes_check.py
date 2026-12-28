"""ctypes on Mac OS 9: the program's own C library and Python's, callbacks, structures, and the Toolbox."""
from ctypes import *
import ctypes, sys, time
libc = CDLL(None)
libc.strlen.restype = c_size_t
print("strlen", libc.strlen(b"Macintosh"))
libc.snprintf.argtypes = [c_char_p, c_size_t, c_char_p]
b = create_string_buffer(80); libc.snprintf(b, 80, b"%d %.3f %s %lld", 42, c_double(2.5), b"text", c_longlong(1 << 40)); print(b.value)
libc.pow.restype = c_double; libc.pow.argtypes = [c_double, c_double]; print("pow", libc.pow(2, 0.5))
CMP = CFUNCTYPE(c_int, POINTER(c_int), POINTER(c_int)); a = (c_int * 10)(5, 3, 9, 1, 7, 2, 8, 0, 6, 4)
libc.qsort(a, len(a), sizeof(c_int), CMP(lambda x, y: x[0] - y[0])); print(list(a))
class div_t(Structure): _fields_ = [("quot", c_int), ("rem", c_int)]
libc.div.restype = div_t; r = libc.div(17, 5); print("div", r.quot, r.rem)
class S(Structure): _fields_ = [("a", c_int), ("d", c_double)]
class T(Structure): _fields_ = [("d", c_double), ("a", c_int)]
print("sizes", sizeof(S), S.d.offset, sizeof(T))
print("pythonapi", pythonapi.PyLong_FromLong and py_object, cast(id(None), py_object).value)
pythonapi.PyUnicode_FromFormat.restype = py_object; print(pythonapi.PyUnicode_FromFormat(b"%s %d", b"made by Python", 7))
try: libc.no_such_function
except AttributeError as e: print("missing:", e)
try: CDLL("NoSuchLib")
except OSError as e: print("missing:", e)
# the Toolbox
tb = ToolboxDLL("InterfaceLib")
t0 = tb.TickCount(); time.sleep(.5); print("half a second is", tb.TickCount() - t0, "ticks")
class Rect(Structure): _fields_ = [(n, c_short) for n in ("top", "left", "bottom", "right")]
v = c_long(); err = tb.Gestalt(int.from_bytes(b"sysv"), byref(v)); print("Gestalt", err, "Mac OS %x.%x.%x" % (v.value >> 8, v.value >> 4 & 15, v.value & 15))
rc = Rect(); tb.SetRect(byref(rc), 10, 20, 110, 220); print("SetRect", rc.left, rc.top, rc.right, rc.bottom)
# Mac OS calls a Python function: through the Mixed Mode Manager, as it calls every callback (ProcInfo: C, a long from two longs)
info = 1 | 3 << 4 | 3 << 6 | 3 << 8
PROC = CFUNCTYPE(c_long, c_long, c_long); f = PROC(lambda x, y: x * 100 + y)
tb.NewRoutineDescriptor.restype = c_void_p; tb.NewRoutineDescriptor.argtypes = [PROC, c_ulong, c_byte]
tb.CallUniversalProc.argtypes = [c_void_p, c_ulong]
upp = tb.NewRoutineDescriptor(f, info, 1); print("called by Mac OS:", tb.CallUniversalProc(upp, info, c_long(12), c_long(34)))
