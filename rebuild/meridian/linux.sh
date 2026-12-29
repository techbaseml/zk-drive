set -eu
name=ZK-DRIVE-62.0.20-linux-x64
mkdir -p stage/"$name"
cp -a linux/ZK-DRIVE-62.0.19-linux-x64/. stage/"$name"/
chmod -R u+rwX,go+rX stage
cp -a deb stage/debian
for dir in stage/"$name" stage/debian/opt/zk-drive; do
  install -m 644 new/app.asar new/game.asar "$dir/resources/"
  sed -i -E 's/62\.0\.[0-9]+/62.0.20/g' "$dir/README-Linux.txt"
  chmod 644 "$dir/README-Linux.txt"
done
sed -i 's/^Version: .*/Version: 62.0.20/' stage/debian/DEBIAN/control
chmod 644 stage/debian/DEBIAN/control
test -u stage/debian/opt/zk-drive/chrome-sandbox
tar czf out/"$name".tar.gz --owner=0 --group=0 -C stage "$name"
dpkg-deb -Zxz -z5 --threads-max=2 --root-owner-group --build stage/debian out/ZK-DRIVE-62.0.20-ubuntu-amd64.deb
mkdir -p packed
tar xpf out/"$name".tar.gz -C packed
dpkg-deb -R out/*.deb packed/debian
diff -qr stage/"$name" packed/"$name"
diff -qr stage/debian packed/debian
dpkg-deb --contents out/*.deb |grep -E 'chrome-sandbox|zk-drive.desktop|/zk-drive$'
sha256sum packed/*/resources/* packed/debian/opt/zk-drive/resources/*
