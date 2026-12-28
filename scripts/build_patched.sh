#!/usr/bin/env bash
set -euo pipefail

python3 scripts/patch_smali.py patches.json

mkdir -p tmp output
java -jar tools/apktool.jar b work/dec -o tmp/patched-unsigned.apk

if command -v zipalign >/dev/null 2>&1; then
  ZIPALIGN=zipalign
elif [ -n "${ANDROID_HOME:-}" ] && ls "$ANDROID_HOME"/build-tools/*/zipalign >/dev/null 2>&1; then
  ZIPALIGN=$(ls -1d "$ANDROID_HOME"/build-tools/*/zipalign | sort -V | tail -1)
else
  echo "no zipalign available" >&2
  exit 1
fi

"$ZIPALIGN" -f 4 tmp/patched-unsigned.apk tmp/patched-aligned.apk

java -jar tools/uber-apk-signer.jar \
  --apks tmp/patched-aligned.apk \
  --out output \
  --allowResign

ls -la output
