/* What the tools in this folder's neighbours look for in <stdio_ext.h>: see compat.c. */
#ifndef MACBASH_STDIO_EXT_H
#define MACBASH_STDIO_EXT_H
#include <stdio.h>
size_t __fpending(FILE *f);
void __fpurge(FILE *f);
int __freading(FILE *f);
int __fwriting(FILE *f);
void __fseterr(FILE *f);
#endif
