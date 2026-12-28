/* macos9.c: libffi's two pieces of assembly for the classic Mac OS (CFM, PowerPC).
   The calling convention is AIX's, and these are aix.S and aix_closure.S written as naked functions, since LLVM does not
   assemble files with AIX's directives. Differences:
   - ffi_call_AIX calls PREP_ARGS through the pointer that it gets.
   - A closure's code is a transition vector whose second word is the closure itself, not a TOC: callers on the Mac put that
     word into r2, but only some put the third into r11 as those on AIX do. libffi's own TOC is in the third word, and the
     address of the helper's code in the fourth.  */

#include <ffi.h>
#include <ffi_common.h>
#include <stdlib.h>

__attribute__((naked, noinline)) void
ffi_call_AIX (extended_cif *ecif, long bytes, unsigned flags, unsigned *rvalue, void (*fn) (void),
              void (*prep_args) (extended_cif *, unsigned *const))
{
  __asm__ ("mflr 0\n\t"
           "stw 28,-16(1)\n\t"
           "stw 29,-12(1)\n\t"
           "stw 30,-8(1)\n\t"
           "stw 31,-4(1)\n\t"
           "stw 0,8(1)\n\t"
           "mr 28,1\n\t"
           "stwux 1,1,4\n\t"
           "mr 31,5\n\t"
           "mr 30,6\n\t"
           "mr 29,7\n\t"
           "stw 2,20(1)\n\t"
           "lwz 0,0(8)\n\t"             /* prep_args (ecif, stack) */
           "mr 4,1\n\t"
           "mtctr 0\n\t"
           "bctrl\n\t"
           "lwz 0,0(29)\n\t"            /* the function's transition vector */
           "mr 12,29\n\t"
           "lwz 2,4(29)\n\t"
           "lwz 11,8(29)\n\t"
           "mtcrf 0x40,31\n\t"
           "mtctr 0\n\t"
           "lwz 3,24(1)\n\t"
           "lwz 4,28(1)\n\t"
           "lwz 5,32(1)\n\t"
           "lwz 6,36(1)\n\t"
           "lwz 7,40(1)\n\t"
           "lwz 8,44(1)\n\t"
           "lwz 9,48(1)\n\t"
           "lwz 10,52(1)\n\t"
           "bc 4,6,1f\n\t"              /* no floating-point arguments */
           "lfd 1,-120(28)\n\t"
           "lfd 2,-112(28)\n\t"
           "lfd 3,-104(28)\n\t"
           "lfd 4,-96(28)\n\t"
           "lfd 5,-88(28)\n\t"
           "lfd 6,-80(28)\n\t"
           "lfd 7,-72(28)\n\t"
           "lfd 8,-64(28)\n\t"
           "lfd 9,-56(28)\n\t"
           "lfd 10,-48(28)\n\t"
           "lfd 11,-40(28)\n\t"
           "lfd 12,-32(28)\n\t"
           "lfd 13,-24(28)\n"
           "1:\n\t"
           "bctrl\n\t"
           "lwz 2,20(1)\n\t"
           "mtcrf 0x01,31\n\t"
           "bc 12,30,4f\n\t"            /* returns nothing, or in memory */
           "bc 12,29,2f\n\t"
           "stw 3,0(30)\n\t"
           "bc 4,28,4f\n\t"
           "stw 4,4(30)\n\t"
           "b 4f\n"
           "2:\n\t"
           "bc 4,28,3f\n\t"
           "stfd 1,0(30)\n\t"
           "b 4f\n"
           "3:\n\t"
           "stfs 1,0(30)\n"
           "4:\n\t"
           "mr 1,28\n\t"
           "lwz 0,8(1)\n\t"
           "lwz 28,-16(1)\n\t"
           "mtlr 0\n\t"
           "lwz 29,-12(1)\n\t"
           "lwz 30,-8(1)\n\t"
           "lwz 31,-4(1)\n\t"
           "blr");
}

__attribute__((naked, noinline)) void
ffi_closure_ASM (void)
{
  __asm__ ("stw 3,24(1)\n\t"            /* the registers' arguments, into the caller's area for them */
           "stw 4,28(1)\n\t"
           "stw 5,32(1)\n\t"
           "stw 6,36(1)\n\t"
           "mflr 0\n\t"
           "stw 7,40(1)\n\t"
           "stw 8,44(1)\n\t"
           "stw 9,48(1)\n\t"
           "stw 10,52(1)\n\t"
           "stw 0,8(1)\n\t"
           "stwu 1,-176(1)\n\t"
           "stfd 1,72(1)\n\t"
           "stfd 2,80(1)\n\t"
           "stfd 3,88(1)\n\t"
           "stfd 4,96(1)\n\t"
           "stfd 5,104(1)\n\t"
           "stfd 6,112(1)\n\t"
           "stfd 7,120(1)\n\t"
           "stfd 8,128(1)\n\t"
           "stfd 9,136(1)\n\t"
           "stfd 10,144(1)\n\t"
           "stfd 11,152(1)\n\t"
           "stfd 12,160(1)\n\t"
           "stfd 13,168(1)\n\t"
           "mr 3,2\n\t"                 /* the closure */
           "lwz 0,12(3)\n\t"            /* the helper's code */
           "lwz 2,8(3)\n\t"             /* libffi's TOC */
           "mtctr 0\n\t"
           "addi 4,1,56\n\t"            /* the result */
           "addi 5,1,200\n\t"
           "addi 6,1,72\n\t"
           "bctrl\n\t"
           "slwi 3,3,4\n\t"             /* the kind of result (PPC_LD_...): 16 bytes of code for each */
           "bcl 20,31,1f\n"
           "1:\n\t"
           "mflr 4\n\t"
           "lwz 0,184(1)\n\t"
           "add 3,3,4\n\t"
           "addi 3,3,28\n\t"            /* from label 1 to the first of them */
           "mtctr 3\n\t"
           "mtlr 0\n\t"
           "bctr\n\t"
           "addi 1,1,176\n\tblr\n\tnop\n\tnop\n\t"                      /* PPC_LD_NONE */
           "lwz 3,56(1)\n\taddi 1,1,176\n\tblr\n\tnop\n\t"              /* PPC_LD_R3 */
           "lwz 3,56(1)\n\tlwz 4,60(1)\n\taddi 1,1,176\n\tblr\n\t"      /* PPC_LD_R3R4 */
           "lfs 1,56(1)\n\taddi 1,1,176\n\tblr\n\tnop\n\t"              /* PPC_LD_F32 */
           "lfd 1,56(1)\n\taddi 1,1,176\n\tblr\n\tnop\n\t"              /* PPC_LD_F64 */
           "lfd 1,56(1)\n\tlfd 2,64(1)\n\taddi 1,1,176\n\tblr\n\t"      /* PPC_LD_F128 */
           "lbz 3,59(1)\n\taddi 1,1,176\n\tblr\n\tnop\n\t"              /* PPC_LD_U8 */
           "lbz 3,59(1)\n\textsb 3,3\n\taddi 1,1,176\n\tblr\n\t"        /* PPC_LD_S8 */
           "lhz 3,58(1)\n\taddi 1,1,176\n\tblr\n\tnop\n\t"              /* PPC_LD_U16 */
           "lha 3,58(1)\n\taddi 1,1,176\n\tblr\n\tnop");                /* PPC_LD_S16 */
}

extern int ffi_closure_helper_DARWIN (ffi_closure *, void *, unsigned long *, void *);

void
ffi_prep_closure_macos9 (void **tramp, void *codeloc)
{
  void **code = (void **) (void *) ffi_closure_ASM, **helper = (void **) (void *) ffi_closure_helper_DARWIN;

  tramp[0] = code[0];
  tramp[1] = codeloc;
  tramp[2] = code[1];
  tramp[3] = helper[0];
}

/* The Darwin convention is not for the Mac OS.  */
void
ffi_call_DARWIN (extended_cif *ecif, long bytes, unsigned flags, unsigned *rvalue, void (*fn) (void),
                 void (*prep_args) (extended_cif *, unsigned *const))
{
  abort ();
}
