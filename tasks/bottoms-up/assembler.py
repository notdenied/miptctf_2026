#!/usr/bin/env python3

import struct
import sys


OPS = {
  "halt":  0,
  "push":  1,
  "pop":   2,
  "add":   3,
  "sub":   4,
  "mul":   5,
  "div":   6,
  "mod":   7,
  "neg":   8,
  "store": 11,
  "load":  12,
  "jmp":   15,
  "jz":    16,
  "jnz":   17,
  "jltz":  18,
  "jgtz":  19,
}

NOARG = {
  "halt",
  "pop",
}

REGARG = {
  "add",
  "sub",
  "mul",
  "div",
  "mod",
  "neg",
  "store",
  "load",
}

LABELARG = {
  "jmp",
  "jz",
  "jnz",
  "jltz",
  "jgtz",
}

IMMARG = {
  "push",
}


class AsmError(Exception):
  pass


def strip_comment(line):
  return line.split(";", 1)[0].strip()


def parse_int(tok):
  try:
    val = int(tok, 0)
  except ValueError:
    raise AsmError(f"invalid integer: {tok}")

  if val < -0x80000000 or val > 0x7fffffff:
    raise AsmError(f"operand out of int32 range: {tok}")

  return val


def parse_reg(tok, lineno):
  val = parse_int(tok)
  if val < 0 or val > 3:
    raise AsmError(f"line {lineno}: register index out of range: {tok}")
  return val


def split_label(line):
  if ":" not in line:
    return None, line

  left, right = line.split(":", 1)
  label = left.strip()
  rest = right.strip()

  if not label:
    raise AsmError("empty label")

  return label, rest


def parse_inst(line, lineno):
  parts = line.split()
  if not parts:
    return None

  mnem = parts[0].lower()

  if mnem not in OPS:
    raise AsmError(f"line {lineno}: unknown instruction: {mnem}")

  if mnem in NOARG:
    if len(parts) != 1:
      raise AsmError(f"line {lineno}: instruction '{mnem}' takes no operand")
    return (mnem, None)

  if len(parts) != 2:
    raise AsmError(f"line {lineno}: instruction '{mnem}' requires one operand")

  return (mnem, parts[1])


class Assembler:
  def __init__(self, ops=None):
    self.ops = dict(OPS if ops is None else ops)

  def first_pass(self, lines):
    labels = {}
    prog = []
    pc = 0

    for lineno, raw in enumerate(lines, 1):
      line = strip_comment(raw)
      if not line:
        continue

      label, rest = split_label(line)
      if label is not None:
        if label in labels:
          raise AsmError(f"line {lineno}: duplicate label: {label}")
        labels[label] = pc
        line = rest

      if not line:
        continue

      inst = parse_inst(line, lineno)
      if inst is not None:
        prog.append((lineno, inst[0], inst[1]))
        pc += 1

    return labels, prog

  def resolve_arg(self, lineno, mnem, argtok, labels):
    if mnem in NOARG:
      return 0

    if mnem in REGARG:
      return parse_reg(argtok, lineno)

    if mnem in IMMARG:
      return parse_int(argtok)

    if mnem in LABELARG:
      if argtok in labels:
        return labels[argtok]
      return parse_int(argtok)

    raise AsmError(f"line {lineno}: unsupported instruction class: {mnem}")

  def second_pass(self, labels, prog):
    out = bytearray()

    for lineno, mnem, argtok in prog:
      op = self.ops[mnem]
      arg = self.resolve_arg(lineno, mnem, argtok, labels)
      insn = ((arg & 0xffffffff) << 32) | (op & 0xffffffff)
      out += struct.pack("<Q", insn)

    return bytes(out)

  def assemble(self, text):
    lines = text.splitlines()
    labels, prog = self.first_pass(lines)
    return self.second_pass(labels, prog)

  def assemble_file(self, inpath):
    with open(inpath, "r", encoding="utf-8") as f:
      return self.assemble(f.read())

  def blob_to_qwords(self, blob):
    if len(blob) % 8 != 0:
      raise AsmError("blob size is not a multiple of 8")

    out = []
    for i in range(0, len(blob), 8):
      out.append(struct.unpack("<Q", blob[i:i + 8])[0])
    return out

  def blob_to_c_array(self, blob, name="code"):
    items = []
    for qword in self.blob_to_qwords(blob):
      items.append(f"0x{qword:016x}ULL")

    body = ",\n  ".join(items)
    return f"uint64_t {name}[] =\n{{\n  {body}\n}};\n"


def assemble(text):
  return Assembler().assemble(text)


def assemble_file(inpath):
  return Assembler().assemble_file(inpath)


def blob_to_c_array(blob, name="code"):
  return Assembler().blob_to_c_array(blob, name)


def main(argv=None):
  if argv is None:
    argv = sys.argv

  if len(argv) != 3:
    print(f"usage: {argv[0]} input.asm output.bin", file=sys.stderr)
    return 1

  try:
    blob = assemble_file(argv[1])
    with open(argv[2], "wb") as f:
      f.write(blob)
  except AsmError as e:
    print(f"error: {e}", file=sys.stderr)
    return 1

  return 0


if __name__ == "__main__":
  raise SystemExit(main())
