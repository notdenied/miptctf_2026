#!/bin/bash

gcc -o chall -fPIE -fstack-protector chall.c -Wl,-z,relro,-z,now -lseccomp
