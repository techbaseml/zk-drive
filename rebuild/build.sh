#!/bin/bash
# Use a fresh, disposable build directory. Don't mix game profiles into packages.
set -euo pipefail
cd "$(dirname "$0")"
work=$(mktemp -d)
cp -R macbuild winbuild meridian "$work/"
cd "$work/meridian"
echo "Building in $work"
gh release download v62.0.19 -R techbaseml/zk-drive --pattern 'ZK-DRIVE-62.0.19-*'
sha256sum -c SHA256SUMS
mv *macOS*.zip ../macbuild/
mv *Setup.exe ../winbuild/
signer=apple-codesign-0.29.0-x86_64-unknown-linux-musl.tar.gz
curl -fsSL --retry 3 "https://github.com/indygreg/apple-platform-rs/releases/download/apple-codesign/0.29.0/$signer" -o "../macbuild/$signer"
bash ../winbuild/provision.sh
bash prepare.sh
dpkg-deb -R *.deb deb
python3 ../macbuild/buildmac.py "$PWD/new" "$PWD/out"
python3 ../winbuild/build.py "$PWD/new/game.asar"
cp ../winbuild/*62.0.20*.exe out/
bash linux.sh
cd out
test "$(find . -maxdepth 1 -type f -name 'ZK-DRIVE-62.0.20-*' | wc -l)" -eq 5
sha256sum ZK-DRIVE-* > SHA256SUMS
sha256sum -c SHA256SUMS
echo "Packages in $PWD"
if [[ -n "${GITHUB_OUTPUT:-}" ]]; then echo "packages=$PWD" >> "$GITHUB_OUTPUT"; fi
