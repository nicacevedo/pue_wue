#!/bin/bash
# Export a deck to PDF with PowerPoint from a fresh copy (avoids PowerPoint's cached document).
set -e
SRC="$1"; OUT="$2"; TMP="$(dirname "$0")/../render/_export_$(date +%s).pptx"
cp "$SRC" "$TMP"
osascript <<OSA
tell application "Microsoft PowerPoint"
	open (POSIX file "$(cd "$(dirname "$TMP")"; pwd)/$(basename "$TMP")")
	delay 5
	save active presentation in (POSIX file "$OUT") as save as PDF
	delay 3
	close active presentation saving no
end tell
OSA
rm -f "$TMP"
