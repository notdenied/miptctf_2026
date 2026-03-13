#!/usr/bin/env bash

set -euo pipefail

SRC_DIR="source"

if [ ! -d "$SRC_DIR" ]; then
  echo "Directory '$SRC_DIR' not found"
  exit 1
fi

# 1. Создаём временную директорию
TMP_DIR="$(mktemp -d /tmp/source_copy.XXXXXX)"

echo "[*] Copying $SRC_DIR to $TMP_DIR"
cp -r "$SRC_DIR" "$TMP_DIR/"

TARGET_DIR="$TMP_DIR/$(basename "$SRC_DIR")"
DOCKERFILE="$TARGET_DIR/Dockerfile"

rm "$TMP_DIR/$(basename "$SRC_DIR")/trusted-executor.c"
echo "int main() {}" > "$TMP_DIR/$(basename "$SRC_DIR")/trusted-executor.c"

# 2. Заменяем MIPT{...} на MIPT{fake_flag}
if [ -f "$DOCKERFILE" ]; then
  echo "[*] Replacing flags/secrets in Dockerfile"
  sed -i -E 's/MIPT\{[^}]*\}/MIPT{fake_flag}/g' "$DOCKERFILE"
  sed -i -E 's/SECRET_KEY\{[^}]*\}/SECRET_KEY{fake_secret}/g' "$DOCKERFILE" || true
else
  echo "[!] Dockerfile not found in $TARGET_DIR"
fi

# 3. Сжимаем папку
rm -rf build
mkdir -p build
ARCHIVE_NAME="build/source.tar.gz"

echo "[*] Creating archive $ARCHIVE_NAME"
tar -C "$TMP_DIR" -czf "$ARCHIVE_NAME" "$(basename "$SRC_DIR")"

rm -rf "$TMP_DIR"

echo "[+] Done"
echo "Archive created: $ARCHIVE_NAME"
