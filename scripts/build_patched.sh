#!/usr/bin/env bash
set -euo pipefail

python3 scripts/patch_smali.py patches.json

rm -rf tmp output sign-in
mkdir -p tmp output sign-in

java -jar tools/apktool.jar b work/dec -o tmp/patched-unsigned.apk

if command -v zipalign >/dev/null 2>&1; then
  ZIPALIGN=zipalign
elif [ -n "${ANDROID_HOME:-}" ] && ls "$ANDROID_HOME"/build-tools/*/zipalign >/dev/null 2>&1; then
  ZIPALIGN=$(ls -1d "$ANDROID_HOME"/build-tools/*/zipalign | sort -V | tail -1)
else
  echo "no zipalign available" >&2
  exit 1
fi

"$ZIPALIGN" -f 4 tmp/patched-unsigned.apk sign-in/com.ichigoreadermobile.apk

cp work/xapk/config.*.apk sign-in/

java -jar tools/uber-apk-signer.jar \
  --apks sign-in \
  --out output \
  --allowResign

for f in output/*-signed.apk; do
  base=$(basename "$f")
  name=$(echo "$base" | sed -E 's/-(aligned-)?signed\.apk$//')
  mv "$f" "output/$name.apk"
done

(cd output && zip -q -r ../tmp/ichigo-patched.xapk *.apk)
zip -q -j tmp/ichigo-patched.xapk work/xapk/manifest.json work/xapk/icon.png

ls -la output
ls -la tmp/ichigo-patched.xapk
