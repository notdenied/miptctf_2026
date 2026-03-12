#!/bin/bash

export PWN_TASKPATH=$(dirname $(realpath ${BASH_SOURCE[0]}))
pwn-deploy-task.sh
