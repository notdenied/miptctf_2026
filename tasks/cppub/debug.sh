#!/bin/bash

docker exec -i pwn-debug bash -c 'kill -9 `pidof gdbserver`'
docker exec -i pwn-debug bash -c 'gdbserver --attach :1338 `pidof chall`' &
gdb -ex 'target remote :31338' \
  -ex 'brva 0x2545' \
  -ex 'brva 0x2406' \
  -ex 'brva 0x22DC' \
  -ex 'c' \
  -ex 'set $vec=$rbp-0x30' \
  -ex 'set $vecbuf=*(long*)$vec' \
  -ex 'x /32gx $vec'
