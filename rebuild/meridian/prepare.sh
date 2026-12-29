#!/bin/bash
set -euo pipefail
npm ci --ignore-scripts --no-audit --no-fund
mkdir linux
tar -xzf ZK-DRIVE-62.0.19-linux-x64.tar.gz -C linux
for kind in app game; do
  node_modules/.bin/asar extract linux/*/resources/"$kind.asar" "$kind"
done
patch --batch --fuzz=0 -p1 -d game < realism.patch
sed -i 's/62\.0\.19/62.0.20/g' app/package.json
node --test physics-test.mjs release-test.mjs
bash package.sh
echo '1b645ad2d812bdfb4c1608fe9bb3e5d89d5faedca12dbed5b054698137037181  new/app.asar
27b674bf73195b30177221ce52e6e0f2ebdfacde5dccc312c82db4ee8129b62f  new/game.asar' | sha256sum -c -
