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

# verify the compiled dex actually carries the tier/lock patches
rm -rf tmp/verify
java -jar tools/apktool.jar d -f tmp/patched-unsigned.apk -o tmp/verify >/dev/null
grep -A6 '^.method public static b(Lb41;Ld41;)Z' tmp/verify/smali/e41.smali | grep -q 'const/4 v0, 0x1'
if grep -q 'Le41;->b(' tmp/verify/smali/g41.smali tmp/verify/smali/rk.smali; then
  echo "verify failed: model lock call still in built dex" >&2
  exit 1
fi
grep -A6 '^.method public final getSubscriptionTier()Ljava/lang/String;' tmp/verify/smali/com/ichigolabs/ichigo/api/MetricsResponse.smali | grep -q 'tier-2'
grep -q 'const-string p0, "tier-2"' tmp/verify/smali/gf0.smali
grep -q "Storage.prototype" tmp/verify/smali/j52.smali
grep -q "remainingUploadLimit" tmp/verify/smali/j52.smali
echo "ok   verify dex: tier-2 getters + metrics DTO, e41.b=true, g41+rk lock removed, webview tier forced"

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
