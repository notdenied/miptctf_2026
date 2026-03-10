#!/bin/bash

export PWN_HANDOUT="chall chall.cpp run.sh Dockerfile docker-compose.yml flag.txt"
export PWN_DEPLOY="chall run.sh Dockerfile docker-compose.yml flag.txt"
export PWN_TASKPATH=$(dirname $(realpath ${BASH_SOURCE[0]}))
${PWN_TASKPATH}/pwn-build-task.sh
