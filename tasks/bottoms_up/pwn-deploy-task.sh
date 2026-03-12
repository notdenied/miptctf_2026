#!/bin/bash

if [[ ! $PWN_TASKPATH =~ ^[a-zA-Z0-9_/.-]+$ ]]; then
  echo "$0: PWN_TASKPATH is not set or malformed"
  exit 1
fi

if [[ ! $PWN_SRVSSH =~ ^[a-zA-Z0-9_.@-]+$ ]]; then
  echo "$0: PWN_SRVSSH is not set or malformed"
  exit 1
fi

if [[ ! $PWN_SRVPATH =~ ^[a-zA-Z0-9_/-]+$ ]]; then
  echo "$0: PWN_SRVPATH is not set or malformed"
  exit 1
fi

TASKDIR=$(realpath $PWN_TASKPATH)
TASKNAME=$(basename $TASKDIR)

if [[ ! $TASKNAME =~ ^[a-zA-Z0-9_-]+$ ]]; then
  echo "$0: Name of task is malformed: $TASKNAME"
  exit 1
fi

if [[ ! -d $TASKDIR ]]; then
  echo "$0: No such task directory: $TASKDIR"
  exit 1
fi

DEPLOY=$TASKDIR/build/$TASKNAME-deploy.tar.gz

if [ ! -f $DEPLOY ]; then
  echo "$0: Missing task deploy archive: $DEPLOY"
  exit 1
fi

SRVDIR=$PWN_SRVPATH/$TASKNAME/

ssh $PWN_SRVSSH "[ -f $SRVDIR/docker-compose.yml ] && docker compose -f $SRVDIR/docker-compose.yml down -v"
ssh $PNW_SRVSSH "[ -f $SRVDIR/docker-compose.yml ] && rm -rf $SRVDIR"
scp $DEPLOY $PWN_SRVSSH:$PWN_SRVPATH/
ssh $PWN_SRVSSH "cd $PWN_SRVPATH && tar -xf $(basename $DEPLOY)"
ssh $PWN_SRVSSH "docker compose -f $SRVDIR/docker-compose.yml up --build -d"
