// gcc -O3 -o chall -fPIE -fstack-protector-all chall.c -Wl,-z,relro,-z,now -lseccomp
// NOTE: after binary rebuild exploitation may be differ

#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
#include <unistd.h>

#define CODESZ  0x100
#define STACKSZ 0x100
#define NREGS   0x004

enum
{
  OP_HALT  = 0,
  OP_PUSH  = 1,
  OP_POP   = 2,
  OP_ADD   = 3,
  OP_SUB   = 4,
  OP_MUL   = 5,
  OP_DIV   = 6,
  OP_MOD   = 7,
  OP_NEG   = 8,
  OP_STORE = 11,
  OP_LOAD  = 12,
  OP_JMP   = 15,
  OP_JZ    = 16,
  OP_JNZ   = 17,
  OP_JLTZ  = 18,
  OP_JGTZ  = 19
};

void error(const char *msg)
{
  fputs(msg, stderr);
  exit(1);
}

void vmrun(const uint64_t *code, size_t codesz)
{
  int32_t stack[STACKSZ] = {};
  int32_t regs [NREGS]   = {};
  register int32_t sp = 0;
  register int32_t ip = 0;

  for (;;)
  {
    uint32_t op   = 0;
    int32_t  arg  = 0;
    uint64_t insn = 0;

    if (ip < 0 || ip >= codesz)
      error("instruction pointer out of bounds\n");

    insn = code[ip++];
    op   = (uint32_t) insn;
    arg  = (int32_t) (insn >> 32);

#ifdef DEBUG
    printf("0x%08x: 0x%08x 0x%08x (0x%08x)\n", ip, op, arg, sp);
#endif

    switch (op)
    {
      case OP_HALT:
        return;

      case OP_PUSH:
        stack[sp++] = arg;
        if (sp == STACKSZ)
          error("stack overflow on push\n");
        break;

      case OP_POP:
        sp--;
        break;

      case OP_ADD:
        if (arg < 0 || arg >= NREGS)
          error("register index out of bounds on add\n");
        regs[0] = regs[0] + regs[arg];
        break;

      case OP_SUB:
        if (arg < 0 || arg >= NREGS)
          error("register index out of bounds on sub\n");
        regs[0] = regs[0] - regs[arg];
        break;

      case OP_MUL:
        if (arg < 0 || arg >= NREGS)
          error("register index out of bounds on mul\n");
        regs[0] = regs[0] * regs[arg];
        break;

      case OP_DIV:
        if (arg < 0 || arg >= NREGS)
          error("register index out of bounds on div\n");
        if (regs[arg] == 0)
          error("invalid div\n");
        regs[0] = regs[0] / regs[arg];
        break;

      case OP_MOD:
        if (arg < 0 || arg >= NREGS)
          error("register index out of bounds on mod\n");
        if (regs[arg] == 0)
          error("invalid mod\n");
        regs[0] = regs[0] % regs[arg];
        break;

      case OP_NEG:
        if (arg < 0 || arg >= NREGS)
          error("register index out of bounds on neg\n");
        regs[arg] = -regs[arg];
        break;

      case OP_STORE:
        if (arg < 0 || arg >= NREGS)
          error("register index out of bounds\n");
        stack[sp++] = regs[arg];
        if (sp == STACKSZ)
          error("stack overflow on store\n");
        break;

      case OP_LOAD:
        if (arg < 0 || arg >= NREGS || sp < 1)
          error("invalid load\n");
        regs[arg] = stack[--sp];
        break;

      case OP_JMP:
        if (arg < 0 || arg >= codesz)
          error("jump target out of bounds on jmp\n");
        ip = arg;
        break;

      case OP_JZ:
        if (arg < 0 || arg >= codesz)
          error("jump target out of bounds on jz\n");
        if (regs[0] == 0)
          ip = arg;
        break;

      case OP_JNZ:
        if (arg < 0 || arg >= codesz)
          error("jump target out of bounds on jnz\n");
        if (regs[0] != 0)
          ip = arg;
        break;

      case OP_JLTZ:
        if (arg < 0 || arg >= codesz)
          error("jump target out of bounds on jltz\n");
        if (regs[0] < 0)
          ip = arg;
        break;

      case OP_JGTZ:
        if (arg < 0 || arg >= codesz)
          error("jump target out of bounds on jgtz\n");
        if (regs[0] > 0)
          ip = arg;
        break;

      default:
        error("invalid opcode\n");
    }
  }
}

int main(void)
{
  uint64_t* code = calloc(CODESZ, sizeof(*code));
  if (!code)
    error("calloc failed");

  ssize_t codesz = read(STDIN_FILENO, code, CODESZ * sizeof(*code));
  if (codesz < 0)
    error("read failed");

  vmrun(code, (size_t)codesz / sizeof(*code));

  return 0;
}
