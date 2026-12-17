#!/bin/bash
# Build a Debian/Ubuntu .deb package for KeepNote (Python 3 / GTK 3)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"

if [ $# -ge 1 ]; then
    PKG_VERSION="$1"
else
    PKG_VERSION="$(python3 -c 'import sys; sys.path.insert(0, "'"$ROOT_DIR"'"); import keepnote; print(keepnote.PROGRAM_VERSION_TEXT)')"
fi

export DEBFULLNAME="${DEBFULLNAME:-Jack Chahar}"
export DEBEMAIL="${DEBEMAIL:-jackchahar59@gmail.com}"
PKG_NAME="keepnote"
CHANGELOG_MSG="${2:-KeepNote ${PKG_VERSION} (Python 3 / GTK 3 edition, December 2026)}"
DATE="$(date -R)"

BUILD_ROOT="$SCRIPT_DIR/build"
STAGE_DIR="$BUILD_ROOT/${PKG_NAME}-${PKG_VERSION}"
OUT_DIR="$ROOT_DIR/dist"

rm -rf "$BUILD_ROOT"
mkdir -p "$STAGE_DIR" "$OUT_DIR"

# Copy clean source tree into staging directory
tar -C "$ROOT_DIR" \
    --exclude='.git' \
    --exclude='dist' \
    --exclude='build' \
    --exclude='pkg/deb/build' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    -cf - . | tar -C "$STAGE_DIR" -xf -

cp -r "$SCRIPT_DIR/debian" "$STAGE_DIR/debian"

# Generate debian/changelog
{
    cat <<EOF
${PKG_NAME} (${PKG_VERSION}-1) unstable; urgency=low

  * ${CHANGELOG_MSG}

 -- ${DEBFULLNAME} <${DEBEMAIL}>  ${DATE}

EOF
    if [ -s "$SCRIPT_DIR/debian/changelog" ]; then
        cat "$SCRIPT_DIR/debian/changelog"
    fi
} > "$STAGE_DIR/debian/changelog"

cd "$STAGE_DIR"
dpkg-buildpackage -us -uc -b

cp -f "$BUILD_ROOT"/${PKG_NAME}_${PKG_VERSION}-1_all.deb "$OUT_DIR/"
cp -f "$BUILD_ROOT"/${PKG_NAME}_${PKG_VERSION}-1_all.deb "$SCRIPT_DIR/"

echo "Built: $OUT_DIR/${PKG_NAME}_${PKG_VERSION}-1_all.deb"