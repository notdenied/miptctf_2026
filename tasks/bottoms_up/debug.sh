#!/bin/bash

docker exec -i pwn-debug bash -c 'kill -9 `pidof gdbserver`'
docker exec -i pwn-debug bash -c 'gdbserver --attach :1338 `pidof chall`' &
gdb -ex 'target remote :31338' \
  -ex 'brva 0x14E8' \
  -ex 'c' \
  -ex 'set $regs=$rsp' \
  -ex 'set $stack=$rsp+0x10'
