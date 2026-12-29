/* Linked into every extension module (mac-cc -shared): dlopen calls it (the SDK's runtime/libc/dlfcn.c), and it runs the
   constructors of the module's global C++ objects. Their destructors run at exit. */
typedef void (*func)(void);
extern const func __preinit_array_start[], __preinit_array_end[], __init_array_start[], __init_array_end[];
void *__dso_handle = &__dso_handle;

void __mac_plugin_start(void) {
  const func *f;
  for (f = __preinit_array_start; f < __preinit_array_end; f++)
    (*f)();
  for (f = __init_array_start; f < __init_array_end; f++)
    (*f)();
}
