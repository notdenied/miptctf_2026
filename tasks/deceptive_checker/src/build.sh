#!/bin/sh
gcc -O2 -s -static -fno-pie -no-pie task.c -o task
mv task ../public/task
