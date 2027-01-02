#!/bin/sh
# Builds dist/bloody.app, a zip, a dmg and sha256 checksums for a GitHub release.
set -eu
cd "$(dirname "$0")/.."

version=$(sed -n 's/.*version: "\([^"]*\)".*/\1/p' package.blood)
name="bloody-${version}-macos-arm64"

scripts/bundle.sh
rm -rf "dist/${name}.zip" "dist/${name}.dmg" "dist/${name}.sha256" dist/dmg

ditto -c -k --keepParent dist/bloody.app "dist/${name}.zip"
mkdir -p dist/dmg
cp -R dist/bloody.app dist/dmg/bloody.app
ln -s /Applications dist/dmg/Applications
hdiutil create -volname "bloody ${version}" -srcfolder dist/dmg -ov -format UDZO "dist/${name}.dmg" >/dev/null
rm -rf dist/dmg

(cd dist && shasum -a 256 "${name}.zip" "${name}.dmg" > "${name}.sha256")
echo "built dist/${name}.zip, dist/${name}.dmg, dist/${name}.sha256"
