#!/usr/bin/python3

import base64
import binascii
import os
import sys
import tempfile

MAX_SIZE = 0x1000
JS_BIN   = "/app/js"

def main():
    try:
        b64 = input("Base64 encoded file: ").strip()
    except EOFError:
        return

    try:
        js = base64.b64decode(b64, validate=True)
    except binascii.Error:
        print("Invalid input", flush=True)
        return

    if len(js) >= MAX_SIZE:
        print("Invalid input", flush=True)
        return

    fd, path = tempfile.mkstemp(prefix="js_", suffix=".js", dir="/tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(js)

        os.execve(JS_BIN, [JS_BIN, '-f', path], os.environ.copy())

        print("execve failed", flush=True)
    except Exception as e:
        print(e, flush=True)

if __name__ == "__main__":
    main()
