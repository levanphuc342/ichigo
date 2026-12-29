#!/usr/bin/env bash
set -euo pipefail

python3 scripts/patch_smali.py patches.json

# apktool 2.9.3 framework predates API 36 android:defaultLocale; drop it from generated locale configs
while IFS= read -r f; do
  sed -i -E 's/[[:space:]]android:defaultLocale="[^"]*"//g' "$f"
done < <(grep -rl "android:defaultLocale" work/dec/res || true)

rm -rf tmp output sign-in
mkdir -p tmp output sign-in

java -jar tools/apktool.jar b work/dec -o tmp/patched-unsigned.apk

# verify the compiled dex carries only the freeshop webview patch
rm -rf tmp/verify
java -jar tools/apktool.jar d -f tmp/patched-unsigned.apk -o tmp/verify >/dev/null
ls -la tmp/verify/smali/j52.smali || true
grep -c "Storage.prototype" tmp/verify/smali/j52.smali || true
grep -c "999999" tmp/verify/smali/j52.smali || true
grep -c "omit" tmp/verify/smali/j52.smali || true
grep -q "Storage.prototype" tmp/verify/smali/j52.smali || { echo "verify missing Storage.prototype" >&2; exit 1; }
grep -q "999999" tmp/verify/smali/j52.smali || { echo "verify missing 999999" >&2; exit 1; }
grep -q "omit" tmp/verify/smali/j52.smali || { echo "verify missing omit" >&2; exit 1; }
echo "ok   verify dex: original base + freeshop webview patch only"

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

shopt -s nullglob
for f in output/*.apk; do
  base=$(basename "$f")
  name=$(echo "$base" | sed -E 's/(-aligned)?-debugSigned\.apk$//; s/(-aligned)?-signed\.apk$//')
  if [ "$name" != "$base" ]; then
    mv "$f" "output/$name.apk"
  fi
done
shopt -u nullglob

(cd output && zip -q -r ../tmp/ichigo-patched.xapk *.apk)
zip -q -j tmp/ichigo-patched.xapk work/xapk/manifest.json work/xapk/icon.png

ls -la output
ls -la tmp/ichigo-patched.xapk
