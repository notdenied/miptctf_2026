#!/bin/bash

export PWN_HANDOUT="entrypoint.py Dockerfile docker-compose.yml flag.txt readflag.c 0001-babbaboon.patch mozconfig commit"
export PWN_DEPLOY="entrypoint.py Dockerfile docker-compose.yml flag.txt readflag.c"
export PWN_TASKPATH=$(dirname $(realpath ${BASH_SOURCE[0]}))
${PWN_TASKPATH}/pwn-build-task.sh
