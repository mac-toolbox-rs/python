"""gen.py N SEED: writes a C program that calls N functions with random signatures through libffi, and the other way round."""
import random, sys
n, seed = int(sys.argv[1]), int(sys.argv[2]); r = random.Random(seed)
S = {'s1': ['int', 'double'], 's2': ['double', 'int'], 's3': ['char', 'char', 'char'], 's4': ['float'], 's5': ['float', 'float'],
     's6': ['short', 'char'], 's7': ['llong'], 's8': ['int'] * 5, 's9': ['double'], 's10': ['char'], 's11': ['s6', 'float', 'double'], 's12': ['double'] * 4}
F = {'char': 'ffi_type_schar', 'uchar': 'ffi_type_uchar', 'short': 'ffi_type_sshort', 'ushort': 'ffi_type_ushort', 'int': 'ffi_type_sint', 'uint': 'ffi_type_uint',
     'llong': 'ffi_type_sint64', 'float': 'ffi_type_float', 'double': 'ffi_type_double', 'ptr': 'ffi_type_pointer'}
val = {'char': lambda: str(r.randint(-128, 127)), 'uchar': lambda: str(r.randint(0, 255)), 'short': lambda: str(r.randint(-32768, 32767)), 'ushort': lambda: str(r.randint(0, 65535)),
       'int': lambda: str(r.randint(-2**31 + 1, 2**31 - 1)), 'uint': lambda: f'{r.randint(0, 2**32 - 1)}u', 'llong': lambda: f'{r.randint(-2**62, 2**62)}LL',
       'float': lambda: f'{r.randint(-9999, 9999) / 8}f', 'double': lambda: repr(r.randint(-10**9, 10**9) / 64), 'ptr': lambda: f'(void *) {r.randint(1, 2**31)}u'}
def value(t): return '{' + ', '.join(map(value, S[t])) + '}' if t in S else val[t]()
def ffi(t): return ('t_' + t) if t in S else F[t]
o = ['#include <ffi.h>', '#include <stdio.h>', '#include <string.h>', 'typedef unsigned char uchar; typedef unsigned short ushort; typedef unsigned uint; typedef long long llong; typedef void *ptr;',
     'static int bad, done; static void fail(const char *w, int f, int a) { if (bad++ < 40) printf("%s %d: %d\\n", w, f, a); }', 'static signed char dummy;']
for t in F: o.append(f'static int eq_{t}(const {t} *a, const {t} *b) {{ return *a == *b; }}')
for t, m in S.items():
    o.append(f'typedef struct {{ {" ".join(f"{x} m{i};" for i, x in enumerate(m))} }} {t};')
    o.append(f'static int eq_{t}(const {t} *a, const {t} *b) {{ return {" && ".join(f"eq_{x}(&a->m{i}, &b->m{i})" for i, x in enumerate(m))}; }}')
    o.append(f'static ffi_type *e_{t}[] = {{ {", ".join("&" + ffi(x) for x in m)}, 0 }}; static ffi_type t_{t} = {{ 0, 0, FFI_TYPE_STRUCT, e_{t} }};')
main = []
for i in range(n):
    args = [r.choice(list(F) + ['double', 'float', 'int'] + list(S)) for _ in range(r.choice([0, 1, 2, 3, 5, 8, 12, 18]))]
    ret = r.choice(['void'] + list(F) + list(S))
    for k, t in enumerate(args): o.append(f'static {t} v{i}_{k} = {value(t)};')
    if ret != 'void': o.append(f'static {ret} r{i} = {value(ret)};')
    sig = ', '.join(f'{t} a{k}' for k, t in enumerate(args)) or 'void'
    o.append(f'__attribute__((noinline)) static {ret} f{i}({sig}) {{ done++; ' + ' '.join(f'if (!eq_{t}(&a{k}, &v{i}_{k})) fail("call", {i}, {k});' for k, t in enumerate(args)) + (f' return r{i};' if ret != 'void' else '') + ' }')
    small = ret in ('char', 'uchar', 'short', 'ushort', 'int', 'uint', 'ptr')
    give = '' if ret == 'void' else f'*(ffi_arg *) out = (ffi_arg) r{i};' if small else f'memcpy(out, &r{i}, sizeof r{i});'
    o.append(f'static void h{i}(ffi_cif *c, void *out, void **a, void *u) {{ done++; if (u != &v_user) fail("user", {i}, 0); ' + ' '.join(f'if (!eq_{t}(a[{k}], &v{i}_{k})) fail("callback", {i}, {k});' for k, t in enumerate(args)) + give + ' }')
    o.append(f'static void t{i}(void) {{ ffi_cif c; ffi_type *at[] = {{ {", ".join(["&" + ffi(t) for t in args] + ["0"])} }}; void *av[] = {{ {", ".join([f"&v{i}_{k}" for k in range(len(args))] + ["0"])} }};')
    o.append(f'  union {{ ffi_arg a; double d; char b[64]; {ret if ret != "void" else "int"} v; }} u; memset(&u, 0, sizeof u); void *code; ffi_closure *cl;')
    o.append(f'  if (ffi_prep_cif(&c, FFI_DEFAULT_ABI, {len(args)}, &{ffi(ret) if ret != "void" else "ffi_type_void"}, at)) {{ fail("prep", {i}, 0); return; }}')
    for t in set(args + [ret]):
        if t in S: o.append(f'  if (t_{t}.size != sizeof({t})) fail("size of {t}", {i}, (int) t_{t}.size);')
    o.append(f'  ffi_call(&c, FFI_FN(f{i}), &u, av);')
    if ret != 'void': o.append(f'  {ret} got = ' + (f'({ret}) u.a' if small else 'u.v') + f'; if (!eq_{ret}(&got, &r{i})) fail("result", {i}, 0);')
    o.append(f'  cl = ffi_closure_alloc(sizeof *cl, &code); if (!cl || ffi_prep_closure_loc(cl, &c, h{i}, &v_user, code)) {{ fail("closure", {i}, 0); return; }}')
    call = f'(({ret} (*)({", ".join(args) or "void"})) code)({", ".join(f"v{i}_{k}" for k in range(len(args)))})'
    o.append(f'  {call}; ' if ret == 'void' else f'  got = {call}; if (!eq_{ret}(&got, &r{i})) fail("callback result", {i}, 0);')
    o.append('  ffi_closure_free(cl); }'); main.append(f't{i}();')
o.insert(6, 'static int v_user;')
o.append('static int cmp(ffi_cif *c, void *out, void **a, void *u) { int x = **(int **) a[0], y = **(int **) a[1]; *(ffi_sarg *) out = (x > y) - (x < y); return 0; }')
o.append('#include <stdlib.h>\nint main(void) { ' + ' '.join(main))
o.append('''  { ffi_cif c; ffi_type *at[] = { &ffi_type_pointer, &ffi_type_pointer }; void *code; ffi_closure *cl = ffi_closure_alloc(sizeof *cl, &code); int a[100], k;
    ffi_prep_cif(&c, FFI_DEFAULT_ABI, 2, &ffi_type_sint, at); ffi_prep_closure_loc(cl, &c, (void (*)(ffi_cif *, void *, void **, void *)) cmp, 0, code);
    for (k = 0; k < 100; k++) a[k] = (k * 37) % 101; qsort(a, 100, sizeof *a, (int (*)(const void *, const void *)) code); for (k = 1; k < 100; k++) if (a[k - 1] > a[k]) fail("qsort", k, 0); }
  { ffi_cif c; ffi_type *at[] = { &ffi_type_pointer, &ffi_type_pointer, &ffi_type_sint, &ffi_type_double, &ffi_type_pointer }; char b[80], *bp = b, *f = "%d %.3f %s", *s = "text"; int i = 42; double d = 2.5; ffi_arg out;
    void *av[] = { &bp, &f, &i, &d, &s }; ffi_prep_cif_var(&c, FFI_DEFAULT_ABI, 2, 5, &ffi_type_sint, at); ffi_call(&c, FFI_FN(sprintf), &out, av); if (strcmp(b, "42 2.500 text")) fail(b, 0, 0); }''')
o.append(f'  printf("%d calls and callbacks of {2 * n}, %d wrong\\n", done, bad); return bad != 0; }}'); print('\n'.join(o))
