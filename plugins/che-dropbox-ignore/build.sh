#!/bin/bash
# Builds bin/dropbox-ignore from Sources/main.swift, for Apple silicon and Intel, macOS 13 or later.
# Run it after each change of the source: users get the built program, and a test compares the two.
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
echo "let sourceSHA256 = \"$(shasum -a 256 Sources/main.swift | cut -d' ' -f1)\"" > "$tmp/Source.swift"
for arch in arm64 x86_64; do
  xcrun swiftc -O -whole-module-optimization -module-name dropbox_ignore -target "$arch-apple-macos13.0" \
    Sources/main.swift "$tmp/Source.swift" -o "$tmp/$arch"
done
strip -x "$tmp/arm64" "$tmp/x86_64"
lipo -create "$tmp/arm64" "$tmp/x86_64" -output "$tmp/dropbox-ignore"
codesign --force --sign - --identifier dropbox-ignore "$tmp/dropbox-ignore"
mv "$tmp/dropbox-ignore" bin/dropbox-ignore
