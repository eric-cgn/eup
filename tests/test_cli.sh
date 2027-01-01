#!/bin/sh
# Host tests for the eup command: both examples (Mill's only if its files have been copied in), and
# the errors it reports. Run by make test.
cd "$(dirname "$0")/.."
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
fail=0
ok() { echo "ok: $1"; }
bad() { echo "FAILED: $1"; fail=1; }

V=$(sed -n 's/^#define EUP_VERSION "\(.*\)"/\1/p' core/version.h)
[ "$(./eup version)" = "eup $V" ] && ok version || bad version
./eup check examples/hello >/dev/null && ok "check hello" || bad "check hello"
./eup check examples/hello/hello.ini >/dev/null && ok "check hello.ini" || bad "check hello.ini"
./eup build examples/hello -o "$T" >/dev/null && ok "build hello" || bad "build hello"
[ -s "$T/Install-Hello-1.0.bin" ] && [ -s "$T/Install-Hello-1.0.hqx" ] && ok "hello outputs" || bad "hello outputs"
# the MacBinary header: name, APPL, EUPi, the bundle flag
head -c 128 "$T/Install-Hello-1.0.bin" | od -An -c | tr -d ' \n' | grep -q 'InstallHello1\.0' && ok "hello name" || bad "hello name"
[ "$(dd if="$T/Install-Hello-1.0.bin" bs=1 skip=65 count=8 2>/dev/null)" = APPLEUPi ] && ok "hello type and creator" || bad "hello type and creator"
[ "$(dd if="$T/Install-Hello-1.0.bin" bs=1 skip=73 count=1 2>/dev/null | od -An -tx1 | tr -d ' ')" = 20 ] && ok "hello bundle flag" || bad "hello bundle flag"
# the data fork (after the 128-byte header) starts with "EUP ", not gzip, so StuffIt Expander leaves it be
[ "$(dd if="$T/Install-Hello-1.0.bin" bs=1 skip=128 count=4 2>/dev/null)" = "EUP " ] && ok "hello data fork" || bad "hello data fork"
head -c 46 "$T/Install-Hello-1.0.hqx" | grep -q '^(This file must be converted with BinHex 4.0)' && ok "hello hqx" || bad "hello hqx"

# errors: by line, and nothing written
mkdir -p "$T/broken/Files"
cp -R examples/hello/. "$T/broken/"
sed -e 's/^types = easy, custom$/types = easy, custm/' -e 's/^text = yes$/text = sure/' examples/hello/hello.ini > "$T/broken/hello.ini"
if ./eup build "$T/broken" -o "$T/out-broken" 2>"$T/err"; then bad "broken INI accepted"; else ok "broken INI refused"; fi
grep -q 'hello.ini:[0-9]*: types: there is no \[type custm\]' "$T/err" && ok "line-numbered error" || { bad "line-numbered error"; cat "$T/err"; }
grep -q 'text: yes or no' "$T/err" && ok "every error reported" || bad "every error reported"
[ ! -e "$T/out-broken" ] && ok "nothing written" || bad "nothing written"
rm "$T/broken/Files/Hello Read Me.txt"
cp examples/hello/hello.ini "$T/broken/hello.ini"
./eup check "$T/broken" 2>"$T/err"; grep -q 'no file or folder "Files:Hello Read Me.txt"' "$T/err" && ok "missing file" || { bad "missing file"; cat "$T/err"; }
cp "$T/broken/hello.ini" "$T/broken/second.ini"
./eup check "$T/broken" 2>"$T/err"; grep -q 'more than one .ini' "$T/err" && ok "two INI files" || bad "two INI files"
{ cat examples/hello/hello.ini; printf '[upgrade]\nremove = Hello Read Me\nkeep = Hello Read Me\n'; } > "$T/broken/hello.ini"
rm "$T/broken/second.ini"; cp "examples/hello/Files/Hello Read Me.txt" "$T/broken/Files/"
./eup check "$T/broken" >"$T/out" 2>"$T/err" && grep -q 'hello.ini:[0-9]*: Warning: "Hello Read Me" is removed and kept' "$T/err" &&
	grep -q 'no errors' "$T/out" && ok "warning" || { bad "warning"; cat "$T/err"; }
{ cat examples/hello/hello.ini; printf '[upgrade]\nrequire = Hello\n'; } > "$T/broken/hello.ini"
if ./eup build "$T/broken" -o "$T/out-require" 2>"$T/err"; then bad "require without detect accepted"; else
	grep -q 'hello.ini:[0-9]*: \[upgrade\]: require needs detect' "$T/err" && [ ! -e "$T/out-require" ] &&
		ok "require without detect" || { bad "require without detect"; cat "$T/err"; }; fi
{ cat examples/hello/hello.ini; printf '[upgrade]\ndetect = Hello\nrequire = Hello\n'; } > "$T/broken/hello.ini"
./eup check "$T/broken" >/dev/null 2>"$T/err" && ok "require" || { bad "require"; cat "$T/err"; }
# the special folders, restart, and system
{ cat examples/hello/hello.ini; printf '[component panel]\nlabel = Panel\nsource = License.txt\nas = Panel\ndestination = %%control_panels%%\nrestart = yes\nsystem = 7\ntypes = easy\n[upgrade]\nremove = %%extensions%%:Old\nkeep = %%apple_menu%%:Settings\n'; } > "$T/broken/hello.ini"
./eup check "$T/broken" >/dev/null 2>"$T/err" && ok "special folders" || { bad "special folders"; cat "$T/err"; }
{ cat examples/hello/hello.ini; printf '[component panel]\nlabel = Panel\nsource = License.txt\nas = Panel\ndestination = %%fonts%%\nsystem = 8\ntypes = easy\n'; } > "$T/broken/hello.ini"
./eup check "$T/broken" >/dev/null 2>"$T/err"; grep -q 'hello.ini:[0-9]*: destination: %fonts% is not in this version' "$T/err" &&
	grep -q 'hello.ini:[0-9]*: system: 6 (before System 7) or 7' "$T/err" && ok "special folder errors" || { bad "special folder errors"; cat "$T/err"; }
printf '[installer]\nproduct = Caf\351\n' > "$T/latin1.ini"
./eup check "$T/latin1.ini" 2>"$T/err"; grep -q 'latin1.ini:2: A character that Mac Roman' "$T/err" && ok "not UTF-8" || { bad "not UTF-8"; cat "$T/err"; }

if [ -f examples/mill/Mill.bin ]; then
	./eup build examples/mill -o "$T" >/dev/null && ok "build mill" || bad "build mill"
	[ "$(dd if="$T/Install-Mill-2.0.1.bin" bs=1 skip=65 count=8 2>/dev/null)" = APPLMiLI ] && ok "mill creator" || bad "mill creator"
else
	echo "skipped: mill (copy Mill's files in: examples/mill/README)"
fi
exit $fail
