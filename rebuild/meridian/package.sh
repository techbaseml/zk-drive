set -eu
mkdir -p new out stage
for kind in game app; do
 node_modules/.bin/asar pack "$kind" new/"$kind".asar
 node_modules/.bin/asar extract new/"$kind".asar "check-$kind"
 diff -qr "$kind" "check-$kind"
done
sha256sum new/*.asar
