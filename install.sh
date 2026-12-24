#!/bin/sh
# Install or update PC Pulse for the current user and put it on the panel.
#   --no-panel   copy the files only, leave the panel alone
set -e
UUID="pc-pulse@puneet"
SRC="$(cd "$(dirname "$0")" && pwd)/$UUID/files/$UUID"
DEST="$HOME/.local/share/cinnamon/applets/$UUID"
mkdir -p "$DEST"
cp -r "$SRC"/. "$DEST"/
cp "$(dirname "$0")/tools/updater.py" "$DEST"/      # the Check for updates button
echo "Installed to $DEST"

BY_HAND="To add it: right click the panel > Applets > PC Pulse > +"
if [ "$1" = "--no-panel" ]; then echo "$BY_HAND"; exit 0; fi
if ! command -v gsettings >/dev/null 2>&1 || ! LIST="$(gsettings get org.cinnamon enabled-applets 2>/dev/null)"; then
    echo "$BY_HAND"; exit 0
fi

case "$LIST" in
*":$UUID:"*)
    dbus-send --session --print-reply --dest=org.Cinnamon.LookingGlass /org/Cinnamon/LookingGlass \
        org.Cinnamon.LookingGlass.ReloadExtension string:"$UUID" string:'APPLET' >/dev/null 2>&1 \
        && echo "Updated and reloaded." || echo "Updated. Log out and in to load the new version."
    ;;
*)
    # First install: left end of the right side of the first panel.
    python3 - "$UUID" <<'PY' && echo "Added to your panel. Click \"Set city\" on it to choose where the weather is for." || echo "$BY_HAND"
import ast, subprocess, sys
def gs(*a):
    return subprocess.run(["gsettings", *a], check=True, capture_output=True, text=True).stdout.strip()
uuid = sys.argv[1]
raw = gs("get", "org.cinnamon", "enabled-applets")
applets = ast.literal_eval(raw.replace("@as ", "", 1))
panel = ast.literal_eval(gs("get", "org.cinnamon", "panels-enabled").replace("@as ", "", 1))[0].split(":")[0]
new_id = int(gs("get", "org.cinnamon", "next-applet-id"))
out = []
for a in applets:
    f = a.split(":")
    if f[0] == "panel" + panel and f[1] == "right":
        f[2] = str(int(f[2]) + 1)
    out.append(":".join(f))
out.append("panel%s:right:0:%s:%d" % (panel, uuid, new_id))
gs("set", "org.cinnamon", "next-applet-id", str(new_id + 1))
gs("set", "org.cinnamon", "enabled-applets", str(out))
PY
    ;;
esac
