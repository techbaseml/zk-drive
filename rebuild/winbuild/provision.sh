#!/bin/bash
# Run in this helper's folder on Linux x64. Package digests are pinned from
# the Debian trixie archive's signed InRelease and verified Packages.xz.
set -euo pipefail
cd "$(dirname "$0")"
get_tool() {
  local url="https://deb.debian.org/debian/pool/main/$1" deb="${1##*/}"
  if [[ ! -e "$deb" ]]; then curl --fail --location --silent --show-error "$url" --output "$deb"; fi
  echo "$2  $deb" | sha256sum --check -
  dpkg-deb -x "$deb" tools
}
get_tool 7/7zip/7zip_25.01+dfsg-1~deb13u2_amd64.deb b2cb210bee3be6a10230b38b8645d71846d19364b157f44fd08e1a54cae1652f
get_tool n/nsis/nsis_3.11-1_amd64.deb e6eb6ffb70f0df09e95dedb2d2cf55ad3c2679f7c2ae357d0c00cc4c83178690
get_tool n/nsis/nsis-common_3.11-1_all.deb 103a3284c1a5356efa0aba90fdfc391c3cde8e7df8726377cef0f98471584047
orig=ZK-DRIVE-62.0.19-win-x64-Setup.exe
if [[ ! -e "$orig" ]]; then gh release download v62.0.19 --repo techbaseml/zk-drive --pattern "$orig"; fi
echo "e98f3cac48c793266ecbab26f7b37bc4d2c3efb73d3e7b4a6840a587295431fe  $orig" | sha256sum --check -
