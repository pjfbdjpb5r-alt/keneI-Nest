#!/usr/bin/env bash
# kerneIsu APK 构建脚本（不依赖 Gradle，直接用 aapt2 / javac / d8 / zipalign / apksigner）
set -euo pipefail

PROJ="$(cd "$(dirname "$0")" && pwd)"
SDK=/home/user/android-sdk
JAVA_HOME=/home/user/jdk17/jdk-17.0.21.1+2
BT="$SDK/build-tools/34.0.0"
PLATFORM="$SDK/platforms/android-34/android.jar"
KS="$PROJ/build/release.keystore"
KS_PASS=fangge123

export PATH="$JAVA_HOME/bin:$PATH"
export JAVA_HOME
cd "$PROJ"

rm -rf build/gen build/obj build/dex build/res.zip build/*.apk build/classes*.txt build/sources.txt
mkdir -p build/gen build/obj build/dex dist

echo "==> [1/6] aapt2 compile 资源"
"$BT/aapt2" compile --dir app/src/main/res -o build/res.zip

echo "==> [2/6] aapt2 link 生成资源 APK 与 R.java"
"$BT/aapt2" link \
  -o build/base-unsigned.apk \
  -I "$PLATFORM" \
  --manifest app/src/main/AndroidManifest.xml \
  -A app/src/main/assets \
  -R build/res.zip \
  --java build/gen \
  --min-sdk-version 21 --target-sdk-version 34 \
  --version-code 10 --version-name 4.5 \
  --auto-add-overlay

echo "==> [3/6] javac 编译 Java"
find app/src/main/java build/gen -name '*.java' > build/sources.txt
javac -encoding UTF-8 -source 1.8 -target 1.8 \
  -bootclasspath "$PLATFORM" -classpath "$PLATFORM" \
  -d build/obj @build/sources.txt 2>&1 | grep -v 'bootstrap class path' || true

echo "==> [4/6] d8 转 dex"
find build/obj -name '*.class' > build/classes.txt
"$BT/d8" --release --lib "$PLATFORM" --min-api 21 --output build/dex build/obj/com/fangge/checklist/*.class

# 把 classes.dex 塞进 APK 根目录
(cd build/dex && zip -q -X "$PROJ/build/base-unsigned.apk" classes.dex)

echo "==> [5/6] zipalign 对齐"
"$BT/zipalign" -f 4 build/base-unsigned.apk build/aligned.apk

echo "==> [6/6] 生成签名并打包"
if [ ! -f "$KS" ]; then
  keytool -genkeypair -keystore "$KS" -alias fangge -keyalg RSA -keysize 2048 \
    -validity 10000 -storepass "$KS_PASS" -keypass "$KS_PASS" \
    -dname "CN=Fangge Checklist, OU=Personal, O=Fangge, L=Qinhuangdao, C=CN" >/dev/null 2>&1
fi
OUT="dist/keneINest-v4.5.apk"
"$BT/apksigner" sign \
  --ks "$KS" --ks-key-alias fangge \
  --ks-pass "pass:$KS_PASS" --key-pass "pass:$KS_PASS" \
  --out "$OUT" build/aligned.apk
"$BT/apksigner" verify --print-certs "$OUT" | head -6

rm -f "$OUT.idsig"
ls -lh "$OUT"