#!/usr/bin/env bash

set -euo pipefail

TASKS_DIR="tasks"

for dir in "$TASKS_DIR"/*/; do
  [ -d "$dir" ] || continue

  dir=${dir%/}
  name=$(basename "$dir")

  [ "$name" != "pages" ] || continue

  echo "========================================"
  echo "[*] Processing task: $name"
  echo "========================================"

  ./build_and_push_task_image.sh $name
done

echo "✅ Done."
