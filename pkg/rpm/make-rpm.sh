#!/bin/bash
# Build a Fedora/RHEL .rpm package for KeepNote (Python 3 / GTK 3)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"

if [ $# -ge 1 ]; then
    PKG_VERSION="$1"
else
    PKG_VERSION="$(python3 -c 'import sys; sys.path.insert(0, "'"$ROOT_DIR"'"); import keepnote; print(keepnote.PROGRAM_VERSION_TEXT)')"
fi

PKG_NAME="keepnote"
TOPDIR="$SCRIPT_DIR/rpmbuild"
OUT_DIR="$ROOT_DIR/dist"
TARBALL="$TOPDIR/SOURCES/${PKG_NAME}-${PKG_VERSION}.tar.gz"

rm -rf "$TOPDIR"
mkdir -p "$TOPDIR"/{BUILD,BUILDROOT,RPMS,SOURCES,SPECS,SRPMS} "$OUT_DIR"

# Create versioned source tarball from repository root
tar -C "$ROOT_DIR" \
    --exclude='.git' \
    --exclude='dist' \
    --exclude='build' \
    --exclude='pkg/deb/build' \
    --exclude='pkg/rpm/rpmbuild' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --transform="s,^\.,${PKG_NAME}-${PKG_VERSION}," \
    -czf "$TARBALL" .

cp "$SCRIPT_DIR/keepnote.spec" "$TOPDIR/SPECS/keepnote.spec"

rpmbuild -ba "$TOPDIR/SPECS/keepnote.spec" \
    --define "_topdir $TOPDIR" \
    --define "keepnote_version $PKG_VERSION"

find "$TOPDIR/RPMS" -name "*.rpm" -exec cp -f {} "$OUT_DIR/" \;

echo "Built RPM package(s) in $OUT_DIR:"
ls -1 "$OUT_DIR"/*.rpm
