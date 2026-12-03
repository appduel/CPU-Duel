#!/usr/bin/env bash
set -euo pipefail
project="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
sdk="${ANDROID_SDK_ROOT:-${ANDROID_HOME:-}}"
tools="${BUILD_TOOLS_DIR:-${sdk}/build-tools/35.0.1}"
platform="${ANDROID_JAR:-${sdk}/platforms/android-35/android.jar}"
out="${1:-${project}/build/CPU-Duel.apk}"
work="$(mktemp -d)";trap 'rm -rf -- "$work"' EXIT
src="$project/app/src/main"
mkdir -p "$work/classes" "$work/dex" "$work/gen" "$(dirname -- "$out")"
"$tools/aapt" package -f -m -J "$work/gen" -M "$src/AndroidManifest.xml" -I "$platform" -S "$src/res" -A "$src/assets" -F "$work/raw.apk"
javac --release 8 -cp "$platform" -d "$work/classes" "$src/java/pe/cpuduel/MainActivity.java" "$work/gen/pe/cpuduel/R.java"
(cd "$work/classes" && jar cf "$work/classes.jar" .)
"$tools/d8" --min-api 29 --lib "$platform" --output "$work/dex" "$work/classes.jar"
(cd "$work/dex" && zip -q "$work/raw.apk" classes.dex)
"$tools/zipalign" -f -p 4 "$work/raw.apk" "$work/aligned.apk"
if [[ "${CPU_UNSIGNED:-0}" == 1 ]]; then
  cp "$work/aligned.apk" "$out"
else
  : "${CPU_KEYSTORE:?Set CPU_KEYSTORE to your private signing keystore}"
  : "${CPU_KEYSTORE_PASS:?Set the signing password in the environment}"
  "$tools/apksigner" sign --v4-signing-enabled false --ks "$CPU_KEYSTORE" --ks-key-alias cpuduel \
    --ks-pass env:CPU_KEYSTORE_PASS --key-pass env:CPU_KEYSTORE_PASS --out "$out" "$work/aligned.apk"
  "$tools/apksigner" verify --verbose "$out"
fi
