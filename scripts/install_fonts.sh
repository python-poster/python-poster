#!/bin/sh
# Install the IBM Plex fonts for the current user, so that Inkscape,
# Illustrator and PDF editors can edit the poster text (Linux, macOS).
# On Windows: select fonts\*.ttf, right-click, Install.
set -eu
src="$(cd "$(dirname "$0")/../fonts" && pwd)"
case "$(uname)" in
  Darwin) dest="$HOME/Library/Fonts" ;;
  *)      dest="${XDG_DATA_HOME:-$HOME/.local/share}/fonts/ibm-plex-posters" ;;
esac
mkdir -p "$dest"
cp "$src"/*.ttf "$dest"/
command -v fc-cache >/dev/null 2>&1 && fc-cache -f "$dest" || true
echo "Installed to $dest"
