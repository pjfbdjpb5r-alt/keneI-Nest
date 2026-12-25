#!/usr/bin/env bash
# 在 Linux 上交叉编译 kerneIsu iOS 版并打包未签名 IPA（工作原理见 README_IOS.md）
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"

THEOS="${THEOS:-/home/user/iosbuild/theos}"
LLVM_BIN="${LLVM_BIN:-/home/user/iosbuild/clang+llvm-18.1.8-x86_64-linux-gnu-ubuntu-18.04/bin}"
LDID_BIN="${LDID_BIN:-/home/user/iosbuild/bin}"
export THEOS
export PATH="$LLVM_BIN:$LDID_BIN:$PATH"

# 页面与安卓版共用同一份 index.html
cp "$ROOT/app/src/main/assets/index.html" "$ROOT/ios/Resources/index.html"

cd "$ROOT/ios"
make clean
make FINALPACKAGE=1

APP="$ROOT/ios/.theos/obj/kerneIsu.app"
OUT="$ROOT/dist/keneINest-ios-v1.4-unsigned.ipa"
TMP="${TMPDIR:-/tmp}/kerneisu-ipa"
rm -rf "$TMP"
mkdir -p "$TMP/Payload"
cp -R "$APP" "$TMP/Payload/"
rm -f "$OUT"
( cd "$TMP" && zip -qry "$OUT" Payload )

echo "built: $OUT"
ls -lh "$OUT"