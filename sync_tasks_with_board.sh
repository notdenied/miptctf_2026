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

  # # 1️⃣ Run build.sh if exists
  # if [ -f "$dir/build.sh" ]; then
  #   echo "[*] Running build.sh for $name"
  #   (
  #     cd "$dir"
  #     chmod +x build.sh
  #     ./build.sh
  #   )
  # else
  #   echo "[*] No build.sh found"
  # fi

  # 2️⃣ Add challenge (safe even if already added)
  echo "[*] Adding challenge"
  ctf challenge add "$dir" || true

  # 3️⃣ Sync or install
  echo "[*] Syncing or installing..."
  ctf challenge sync "$name" || ctf challenge install "$name"

  echo
done

echo "✅ Done."

cd ../
