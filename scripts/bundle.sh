#!/bin/sh
# Builds dist/bloody.app around a release binary.
set -eu
cd "$(dirname "$0")/.."
export PATH="$HOME/.blood/bin:$PATH"

version=$(sed -n 's/.*version: "\([^"]*\)".*/\1/p' package.blood)
blood build bloody.main -o dist/bloody --release --opt 3 --lto thin

mkdir -p dist/bloody.app/Contents/MacOS
cp dist/bloody dist/bloody.app/Contents/MacOS/bloody
cat > dist/bloody.app/Contents/Info.plist <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key><string>bloody</string>
    <key>CFBundleIdentifier</key><string>dev.bloody.terminal</string>
    <key>CFBundleName</key><string>bloody</string>
    <key>CFBundleDisplayName</key><string>bloody</string>
    <key>CFBundlePackageType</key><string>APPL</string>
    <key>CFBundleShortVersionString</key><string>${version}</string>
    <key>CFBundleVersion</key><string>${version}</string>
    <key>LSMinimumSystemVersion</key><string>11.0</string>
    <key>NSHighResolutionCapable</key><true/>
    <key>NSPrincipalClass</key><string>NSApplication</string>
</dict>
</plist>
PLIST
# The linker-signed binary alone is not a valid bundle signature: Finder refuses to launch it.
codesign --force --sign - --identifier dev.bloody.terminal dist/bloody.app
codesign --verify --strict dist/bloody.app
echo "built dist/bloody.app ${version}"
