# Crackme

**Category:** Reverse Engineering  
**Difficulty:** Medium

## Description

This binary runs on a modified SCR1 RISC-V CPU that implements proprietary custom instructions. The flag checker uses these custom instructions extensively to verify a 32-byte input. Your task is to reverse the verification algorithm and recover the flag.

The binary expects no input — the data to check is embedded. Find the value that passes the check.

## Files

- `crackme.elf` / `crackme.dump` — the challenge binary
- `solve.py` — reference solution

## Hints

1. The CPU extends RISC-V with custom opcodes. Look for non-standard instruction encodings in the disassembly.
2. Four custom instruction types are used: loading constants, XOR, shift-left-by-2, and shift-right-by-2.
3. The transform is invertible. If you understand the forward direction, you can reverse it.

## Building

From the `scr1` directory:

```bash
make
```

The ELF and hex will be in the build directory. Use `crackme.dump` for disassembly.

## Solution

The flag is `mipt{custom_instr_crackme_b51a3}`. Run `python3 solve.py` to verify.
