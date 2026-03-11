#!/usr/bin/env bash

set -euo pipefail

TASKS_DIR="tasks"

cd $TASKS_DIR

for dir in */; do
  [ -d "$dir" ] || continue

  dir=${dir%/}
  name=$(basename "$dir")

  [ "$name" != "pages" ] || continue

  echo "========================================"
  echo "[*] Processing task: $name"
  echo "========================================"

  # Run build.sh if exists
  if [ -f "$dir/build.sh" ]; then
    echo "[*] Running build.sh for $name"
    (
      cd "$dir"
      chmod +x build.sh
      ./build.sh
    )
  else
    echo "[*] No build.sh found"
  fi

  echo
done

echo "✅ Done."

cd ../
