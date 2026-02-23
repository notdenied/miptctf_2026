#!/bin/sh
set -e

# Substitute environment variables into HTML and JS template files
for f in /usr/share/nginx/html/*.html /usr/share/nginx/html/js/env.js; do
    if [ -f "$f" ]; then
        envsubst '${CTF_NAME} ${QUALS_DATE} ${FINALS_DATE} ${BOARD_URL}' < "$f" > "$f.tmp"
        mv "$f.tmp" "$f"
    fi
done

exec nginx -g 'daemon off;'
