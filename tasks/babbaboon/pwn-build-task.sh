#!/bin/bash

set -e

if [[ ! $PWN_TASKPATH =~ ^[a-zA-Z0-9_/.-]+$ ]]; then
  echo "$0: PWN_TASKPATH is not set or malformed"
  exit 1
fi

if [[ -z "$PWN_HANDOUT" ]]; then
  echo "$0: PWN_HANDOUT is not set"
  exit 1
fi

if [[ -z "$PWN_DEPLOY" ]]; then
  echo "$0: PWN_DEPLOY is not set"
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

cd $TASKDIR

rm -rf ./build/
mkdir -p ./build/


mkdir $TASKNAME
cp -r $PWN_HANDOUT $TASKNAME/
gunzip -c js.gz > $TASKNAME/js
find $TASKNAME/ -type f -print0 | xargs -0 sed -i 's/MIPT{.*}/MIPT{REDACTED}/g'
tar -caf ./build/$TASKNAME.tar.gz $TASKNAME/
rm -rf $TASKNAME

mkdir $TASKNAME
cp -r $PWN_DEPLOY $TASKNAME/
gunzip -c js.gz > $TASKNAME/js
tar -caf ./build/$TASKNAME-deploy.tar.gz $TASKNAME/
rm -rf $TASKNAME
